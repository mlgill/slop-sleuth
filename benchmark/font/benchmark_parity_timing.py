# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Timing for only the engine rule families represented in the font."""

import csv
import json
import random
import sys
from pathlib import Path
from time import perf_counter_ns

from benchmark_font_timing import shape_only
from benchmark_fonts import (
    ASSET,
    BASELINE,
    DEFAULT_PIPELINE,
    PATTERNS,
    QUALITY_PIPELINE,
)
from verify_profiles import shape

from slop_sleuth import analyze_text
from slop_sleuth.rules.pipeline import Pipeline


def engine_spans(text, mode, pipeline):
    hits = analyze_text(text, pipeline=pipeline)["violations"]
    return {
        (v["start"], v["end"])
        for v in hits
        if v["match"].casefold() in PATTERNS[mode].get(v["rule"], ())
    }


def main():
    rows = json.loads(Path(sys.argv[1]).read_text())
    indices = random.Random(7).sample(range(len(rows)), 136)
    cases = {}
    for mode, pipeline, tag in [
        ("Default", DEFAULT_PIPELINE, "ss01"),
        ("Quality", QUALITY_PIPELINE, "ss02"),
        ("All", BASELINE, "ss03"),
    ]:
        matching = Pipeline(
            [rule for rule in pipeline.rules if rule.name in PATTERNS[mode]]
        )
        print(mode, len(matching.rules), "engine rules", flush=True)
        cases[mode, "Engine matched rules"] = lambda t, m=mode, p=matching: (
            engine_spans(t, m, p)
        )
        cases[mode, "Font shaping"] = lambda t, tag=tag: shape_only(t, tag)
        cases[mode, "Font + extraction"] = lambda t, tag=tag: shape(
            ASSET, t, tag, False
        )
    with Path(sys.argv[2]).open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["round", "row", "profile", "implementation", "ns"])
        for n in range(4):
            order = list(cases)
            if n % 2:
                order.reverse()
            for key in order:
                for i in indices[:8]:
                    cases[key](rows[i])
                for i in indices[8:]:
                    start = perf_counter_ns()
                    result = cases[key](rows[i])
                    elapsed = perf_counter_ns() - start
                    writer.writerow([n + 1, i, *key, elapsed])
                    del result
            print("Finished round", n + 1, flush=True)


if __name__ == "__main__":
    main()
