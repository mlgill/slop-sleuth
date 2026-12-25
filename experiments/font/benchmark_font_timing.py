# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Paired warm timings of shaping and full-document analysis."""

import csv
import json
import random
import sys
from pathlib import Path
from time import perf_counter_ns

import uharfbuzz as hb
from benchmark_fonts import ASSET, BASELINE, QUALITY_PIPELINE, analyze_text, shape
from verify_profiles import face

from slop_sleuth.rules.presets import load_preset


def shape_only(text, tag=None):
    font, _ = face(ASSET)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction, buf.script, buf.language = "ltr", "Latn", "en"
    hb.shape(font, buf, {tag: True} if tag else {})
    return buf


def main():
    rows = json.loads(Path(sys.argv[1]).read_text())
    indices = random.Random(7).sample(range(len(rows)), 136)
    default = load_preset("default")
    cases = {
        "Engine Default": lambda t: analyze_text(t, pipeline=default),
        "Engine Quality": lambda t: analyze_text(t, pipeline=QUALITY_PIPELINE),
        "Engine Baseline": lambda t: analyze_text(t, pipeline=BASELINE),
        "Font Off": lambda t: shape_only(t),
        "Font Default": lambda t: shape_only(t, "ss01"),
        "Font Quality": lambda t: shape_only(t, "ss02"),
        "Font All": lambda t: shape_only(t, "ss03"),
        "Default + extraction": lambda t: shape(ASSET, t, "ss01", False),
        "Quality + extraction": lambda t: shape(ASSET, t, "ss02", False),
        "All + extraction": lambda t: shape(ASSET, t, "ss03", False),
    }
    with Path(sys.argv[2]).open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["round", "row", "mode", "ns"])
        for round_no in range(4):
            order = list(cases)
            if round_no % 2:
                order.reverse()
            for name in order:
                for i in indices[:8]:
                    cases[name](rows[i])
                for i in indices[8:]:
                    start = perf_counter_ns()
                    result = cases[name](rows[i])
                    elapsed = perf_counter_ns() - start
                    writer.writerow([round_no + 1, i, name, elapsed])
                    del result
            print("Finished round", round_no + 1, flush=True)


if __name__ == "__main__":
    main()
