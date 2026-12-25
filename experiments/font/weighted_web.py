# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1","uharfbuzz==0.53.3","slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Generate an offline width-only WebKit test. No viewer changes."""
import json
from weighted_score import ROOT, OUT, TAGS, FEATURES, ASSET, UNIT
from fontTools.ttLib import TTFont
from base64 import b64encode

cases = {f"{name}_{phase}": (ROOT / "examples" / name / f"{phase}.md").read_text()
         for name in ("library-workshop", "collaboration") for phase in ("before", "after")}
upem = TTFont(OUT)["head"].unitsPerEm
data = lambda path: b64encode(path.read_bytes()).decode()
html = f'''<!doctype html><meta charset="utf-8">
<style>
@font-face {{font-family: Score; src:url(data:font/ttf;base64,{data(OUT)});}}
@font-face {{font-family: Original; src:url(data:font/ttf;base64,{data(ASSET)});}}
span {{position:absolute;left:-100000px;top:0;white-space:pre;font-size:{upem/16}px;
font-kerning:normal;line-height:1;}}
</style><script>
const cases={json.dumps(cases)}, tags={json.dumps(TAGS)}, marks={json.dumps(list(FEATURES))};
const unit={UNIT/16};
async function run() {{
 await Promise.all([document.fonts.load("64px Score"),document.fonts.load("64px Original")]);
 function width(text,family,tag) {{
   const node=document.createElement("span");
   node.style.fontFamily=family; node.style.fontFeatureSettings=Object.values(tags).concat(marks).map(t=>'"'+t+'" '+(t===tag?1:0)).join(",");
   document.body.append(node);
   let sum=0;
   for (const line of text.split("\\n")) {{
     node.textContent=line;
     sum+=node.getBoundingClientRect().width;
   }}
   node.remove(); return sum;
 }}
 const out={{}};
 for(const [name,text] of Object.entries(cases)) {{
  const off=width(text,"Score"), original=width(text,"Original");
  out[name]={{off,original,mark_deltas:Object.fromEntries(marks.map(t=>[t,width(text,"Score",t)-off])),
  raw:Object.fromEntries(Object.entries(tags).map(([p,t])=>[p,(width(text,"Score",t)-off)/unit]))}};
 }}
 return out;
}}
</script><body></body>'''
OUT.with_name("weighted-webkit.html").write_text(html)
