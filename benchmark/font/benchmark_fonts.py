# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Compare actual shaped marks with exact engine spans on the pinned corpus."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import uharfbuzz as hb
from build_select import ASSET, DEFAULT, QUALITY
from verify_profiles import shape

from slop_sleuth import analyze_text
from slop_sleuth.rules.pipeline import Pipeline
from slop_sleuth.rules.presets import load_preset
from slop_sleuth.rules.sentence.slop_phrase import _SLOP_PHRASES_LITERAL
from slop_sleuth_reader.font.browser import scoring_pipeline

BASELINE = scoring_pipeline("Baseline")
DEFAULT_PIPELINE = load_preset("default")
DEFAULT_NAMES = {rule.name for rule in DEFAULT_PIPELINE.rules}
QUALITY_NAMES = {rule.name for rule in load_preset("writing_quality").rules} | {
    "substantial_prose_style"
}
assert not DEFAULT_NAMES & QUALITY_NAMES
QUALITY_PIPELINE = Pipeline(
    [rule for rule in BASELINE.rules if rule.name in QUALITY_NAMES]
)

MODES = {
    "Default": (ASSET, "ss01", DEFAULT),
    "Quality": (ASSET, "ss02", QUALITY),
    "All": (ASSET, "ss03", DEFAULT | QUALITY),
    "Initial Default": (
        ASSET.with_name("SleuthDefault.ttf"),
        "calt",
        {"slop_word": DEFAULT["slop_word"], "slop_phrase": DEFAULT["slop_phrase"]},
    ),
}


def compiled_patterns(patterns):
    """Map finite spellings back to the engine's finding names."""
    out = {}
    for key, terms in patterns.items():
        name = {"openers": "tone", "disclosures": "ai_disclosure"}.get(key, key)
        out.setdefault(name, set()).update(t.casefold() for t in terms)
    return out


PATTERNS = {name: compiled_patterns(rules) for name, (_, _, rules) in MODES.items()}


def measure(item):
    index, text = item
    hits_by_mode = {
        "Default": analyze_text(text, pipeline=DEFAULT_PIPELINE)["violations"],
        "Quality": analyze_text(text, pipeline=QUALITY_PIPELINE)["violations"],
        "All": analyze_text(text, pipeline=BASELINE)["violations"],
    }
    hits_by_mode["Initial Default"] = hits_by_mode["Default"]
    result = {"row": index}
    for name, (path, tag, _) in MODES.items():
        hits = hits_by_mode[name]
        reference = {(v["start"], v["end"]) for v in hits}
        marks = shape(path, text, tag, False)
        matches = reference & marks
        eligible = {
            (v["start"], v["end"])
            for v in hits
            if v["match"].casefold() in PATTERNS[name].get(v["rule"], ())
        }
        result[name] = {
            "compiled_reference": len(eligible),
            "compiled_matched": len(eligible & marks),
            "engine": len(reference),
            "marks": len(marks),
            "matched": len(matches),
            "extra": len(marks - reference),
            "missed": len(reference - marks),
            "engine_page": int(bool(reference)),
            "marked_page": int(bool(marks)),
            "matched_page": int(bool(matches)),
        }
        if name in ("Default", "Initial Default"):
            literals = {
                (v["start"], v["end"])
                for v in hits
                if v["rule"] == "slop_word"
                or (v["rule"] == "slop_phrase" and v["match"] in _SLOP_PHRASES_LITERAL)
            }
            result[name]["literal_reference"] = len(literals)
            result[name]["literal_matched"] = len(literals & marks)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rows", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--workers", type=int, default=6)
    args = p.parse_args()
    rows = json.loads(args.rows.read_text())
    assert len(rows) == 9001 and all(isinstance(r, str) for r in rows)
    totals = {name: Counter() for name in MODES}
    args.output.mkdir(parents=True, exist_ok=True)
    with (
        Pool(args.workers) as pool,
        (args.output / "font-comparison-pages.csv").open("w") as f,
    ):
        writer = None
        for row in pool.imap(measure, enumerate(rows), chunksize=10):
            if row["row"] % 1000 == 0:
                print("Completed", row["row"], flush=True)
            for name, metrics in row.items():
                if name == "row":
                    continue
                totals[name].update(metrics)
                record = {"row": row["row"], "font": name} | metrics
                if writer is None:
                    writer = csv.DictWriter(
                        f,
                        fieldnames=list(record)
                        + ["literal_reference", "literal_matched"],
                    )
                    # Default is the first mode: avoid duplicate field names.
                    writer.fieldnames = list(dict.fromkeys(writer.fieldnames))
                    writer.writeheader()
                writer.writerow(record)
    meta = {
        "pages": len(rows),
        "rows_sha256": hashlib.sha256(args.rows.read_bytes()).hexdigest(),
        "select_font_sha256": hashlib.sha256(ASSET.read_bytes()).hexdigest(),
        "initial_font_sha256": hashlib.sha256(
            ASSET.with_name("SleuthDefault.ttf").read_bytes()
        ).hexdigest(),
        "harfbuzz": hb.version_string(),
        "counts": totals,
    }
    (args.output / "font-comparison.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
