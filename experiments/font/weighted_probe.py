# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1","uharfbuzz==0.53.3","slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Compare DOM width, Canvas width and explicit HarfBuzz shaping on macOS WebKit."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import shutil
import subprocess
import tarfile
import tempfile
from threading import Thread
from time import perf_counter
from pathlib import Path

import uharfbuzz as hb
from weighted_score import ROOT, OUT, TAGS, ASSET, UNIT, shape

def cases():
    examples = {f"{name}_{phase}": (ROOT / "examples" / name / f"{phase}.md").read_text()
                for name in ("library-workshop", "collaboration") for phase in ("before","after")}
    probes = ["robust", "a robust bridge", "robustness", "in order to", "whether or not",
              "end result", "as of my knowledge cutoff.", "in order to in order to",
              "It worked. Certainly, we continued.", "It worked.\nCertainly, we continued."]
    return examples | {f"probe {i+1}: {s}":s for i,s in enumerate(probes)}

def hb_measure(font,text,tag):
    return sum(shape(font,text,tag)[1])

def native_hb(fixture):
    font = hb.Font(hb.Face(OUT.read_bytes()))
    result = {"version": hb.version_string(), "cases": {}, "timingsMsPerProfile": {}}
    for name,text in fixture["cases"].items():
        off=hb_measure(font,text,None)
        result["cases"][name]={"off":off,"raw":{p:(hb_measure(font,text,t)-off)//UNIT for p,t in TAGS.items()}}
        if "_" in name:
            begin=perf_counter()
            for _ in range(fixture["repetitions"]):
                for tag in TAGS.values():
                    hb_measure(font,text,tag)-hb_measure(font,text,None)
            result["timingsMsPerProfile"][name]=(perf_counter()-begin)*1000/(fixture["repetitions"]*len(TAGS))
    return result

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_): pass

def run(wasm,repetitions):
    folder=OUT.parent
    with tempfile.TemporaryDirectory(prefix="sleuth-shaping-") as tmp:
        directory=Path(tmp)
        for asset in (OUT,ASSET,folder/"weighted_probe.html"):
            shutil.copyfile(asset,directory/asset.name)
        fixture={"cases":cases(),"tags":TAGS,"unit":UNIT,
                 "upem":hb.Face(OUT.read_bytes()).upem,"repetitions":repetitions,"wasm":wasm}
        (directory/"fixtures.json").write_text(json.dumps(fixture))
        if wasm:
            package=subprocess.check_output(["npm","pack","--silent","--pack-destination",tmp,"harfbuzzjs@1.6.4"],text=True).strip()
            target=directory/"hb"
            target.mkdir()
            with tarfile.open(directory/package) as archive:
                for file in ("index.mjs","harfbuzz.js","harfbuzz.wasm"):
                    (target/file).write_bytes(archive.extractfile("package/dist/"+file).read())
        binary=directory/"webkit"
        subprocess.run(["clang","-fobjc-arc","-framework","WebKit","-framework","AppKit",
                        str(folder/"weighted_webkit.m"),"-o",str(binary)],check=True)
        server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=tmp))
        worker=Thread(target=server.serve_forever,daemon=True)
        worker.start()
        try:
            web=json.loads(subprocess.check_output([str(binary),f"http://127.0.0.1:{server.server_port}/weighted_probe.html"],text=True,timeout=180))
        finally:
            server.shutdown()
            server.server_close()
        native=native_hb(fixture)
        binary=directory/"coretext"
        subprocess.run(["clang","-fobjc-arc","-framework","Foundation","-framework","CoreText",
                        "-framework","CoreGraphics",str(folder/"weighted_coretext.m"),"-o",str(binary)],check=True)
        core=json.loads(subprocess.check_output([str(binary),str(directory/"fixtures.json")],
                                                text=True,cwd=ROOT))

        for name,row in web["cases"].items():
            expected=native["cases"][name]["raw"]
            assert core["cases"][name]["raw"]==expected,(name,core["cases"][name],expected)
            assert row["canvas"]["raw"]==expected,(name, row["canvas"]["raw"],expected)
            assert row["canvas"]["off"]==row["canvas"]["original"],name
            assert not any(row["canvas"]["markDeltas"].values()),name
            if wasm: assert row["wasm"]["raw"]==expected,(name,row["wasm"],expected)
        return {"fixtures":fixture,"nativeHarfBuzz":native,"nativeCoreText":core,"webkit":web}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--wasm",action="store_true",help="Try pinned HarfBuzzJS using an isolated temporary npm download")
    parser.add_argument("--repetitions",type=int,default=20)
    args=parser.parse_args()
    print(json.dumps(run(args.wasm,args.repetitions),indent=2))
