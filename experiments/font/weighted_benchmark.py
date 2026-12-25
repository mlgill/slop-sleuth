# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1","uharfbuzz==0.53.3","slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Reproducible sample of the newspaper benchmark, raw finite penalties only."""

import hashlib
import json
import random
import sys
from pathlib import Path

import uharfbuzz as hb
from weighted_score import ASSET, OUT, TAGS, evaluate

source = Path(sys.argv[1])
texts = json.loads(source.read_text())
indices = sorted(random.Random(20261225).sample(range(len(texts)), 200))
faces = [hb.Font(hb.Face(path.read_bytes())) for path in (ASSET, OUT)]
result = {
    p: {
        "font_raw": 0,
        "finite_raw": 0,
        "full_raw": 0,
        "exact_rows": 0,
        "absolute_error": 0,
        "excess_points": 0,
        "missing_points": 0,
        "disagreements": [],
    }
    for p in TAGS
}
for i in indices:
    for p, r in evaluate(texts[i], faces).items():
        stat = result[p]
        delta = r["font_raw"] - r["engine_finite_raw"]
        stat["font_raw"] += r["font_raw"]
        stat["finite_raw"] += r["engine_finite_raw"]
        stat["full_raw"] += r["engine_full_raw"]
        stat["exact_rows"] += delta == 0
        stat["absolute_error"] += abs(delta)
        stat["excess_points"] += max(0, delta)
        stat["missing_points"] += max(0, -delta)
        if delta:
            stat["disagreements"].append(
                {
                    "row": i,
                    "font_raw": r["font_raw"],
                    "finite_raw": r["engine_finite_raw"],
                }
            )
print(
    json.dumps(
        {
            "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "population": len(texts),
            "sample_size": len(indices),
            "sample_seed": 20261225,
            "indices": indices,
            "results": result,
        },
        indent=2,
    )
)
