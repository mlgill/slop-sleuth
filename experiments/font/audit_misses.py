# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Print context for missed spans in the pinned newspaper benchmark."""
import csv,json,sys
from pathlib import Path
from collections import Counter
from benchmark_fonts import ASSET, DEFAULT_PIPELINE, QUALITY_PIPELINE, BASELINE, PATTERNS
from verify_profiles import shape
from slop_sleuth import analyze_text

d=Path(sys.argv[1])
rows=json.loads(Path(sys.argv[2]).read_text())
data=list(csv.DictReader((d/"font-comparison-pages.csv").open()))
counts=Counter()
for mode,p,tag in (("Default",DEFAULT_PIPELINE,"ss01"),("Quality",QUALITY_PIPELINE,"ss02"),("All",BASELINE,"ss03")):
    chosen=[int(r["row"]) for r in data if r["font"]==mode and int(r["compiled_reference"])>int(r["compiled_matched"])]
    # Include known overlapping phrase case, plus representative misses.
    chosen=list(dict.fromkeys(chosen+([1511] if mode in ("Default","All") else [])))
    for i in chosen:
        t=rows[i]; marks=shape(ASSET,t,tag,False)
        for v in analyze_text(t,pipeline=p)["violations"]:
            a,b=v["start"],v["end"]
            if v["match"].casefold() in PATTERNS[mode].get(v["rule"],()) and (a,b) not in marks:
                k=(mode,v["rule"])
                counts[k]+=1

                print(json.dumps({"mode":mode,"row":i,"rule":v["rule"],"span":[a,b],"match":v["match"],"source":t[a:b],"context":t[max(0,a-45):min(len(t),b+45)],"overlapping_marks":[{"span":[i,j],"text":t[i:j]} for i,j in sorted(marks) if i<b and j>a]}),flush=True)
