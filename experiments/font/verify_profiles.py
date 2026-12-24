# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Exercise rendered glyphs, then optionally compare exact newspaper offsets."""

import json
import sys
from collections import Counter
from functools import cache, partial
from multiprocessing import Pool
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TypeAlias

import uharfbuzz as hb
from profiles import (
    BATCHES,
    HERE,
    NAMES,
    OPENERS,
    PROFILES,
    SUBSTRINGS,
    TAGS,
    Rules,
    build,
)

from slop_sleuth import analyze_text
from slop_sleuth.rules.pipeline import Pipeline
from slop_sleuth.rules.presets import load_preset

Spans: TypeAlias = set[tuple[int, int]]


@cache
def face(path: Path) -> tuple[hb.Font, set[int]]:
    """Find marked glyph IDs in this face."""
    font = hb.Font(hb.Face(path.read_bytes()))
    return font, {
        i
        for i in range(font.face.glyph_count)
        if font.glyph_to_string(i).endswith(".flag")
    }


def shape(path: Path, text: str, tag: str, check: bool) -> Spans:
    """Use v1's English run and adjacent cluster definition."""
    font, flags = face(path)

    def render(enabled: bool) -> hb.Buffer:
        """Shape the same run with one feature selected or disabled."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.direction, buf.script, buf.language = "ltr", "Latn", "en"
        hb.shape(font, buf, {tag: enabled})
        return buf

    on = render(True)
    indices = {g.cluster for g in on.glyph_infos if g.codepoint in flags}
    if check:
        off = render(False)
        assert not any(g.codepoint in flags for g in off.glyph_infos)
        assert [p.x_advance for p in on.glyph_positions] == [
            p.x_advance for p in off.glyph_positions
        ], (path, tag, text[:100])
    return set(
        zip(
            sorted(i for i in indices if i - 1 not in indices),
            sorted(i + 1 for i in indices if i + 1 not in indices),
            strict=True,
        )
    )


def check_terms(path: Path, tag: str, rules: Rules) -> None:
    """Exercise every spelling in isolation, in caps and beside punctuation."""
    for key, terms in rules.items():
        for term in terms:
            lead = ". " if key == "openers" else "("
            text = f"{lead}{term}! {lead}{term.upper()}!"
            start = len(lead)
            end = start + len(term)
            want = {(start, end), (end + 2 + start, 2 * end + 2)}
            found = shape(path, text, tag, True)
            assert found == want, (path, tag, text, found, want)
    print(path.name, tag, "passed", flush=True)


def batches(folder: Path) -> None:
    """Check partial expressions, word edges and the scope of each batch."""
    for batch, rules in BATCHES.items():
        build(folder, batch, {"calt": rules})
        path = folder / f"Sleuth{batch}.ttf"
        check_terms(path, "calt", rules)
        assert not shape(
            path,
            "preRobust _robust robust2 robustness érobust many show, studies believe. I cannot cutoff. In  summary. Certainly? It is absolutely right.",
            "calt",
            True,
        )
    assert not shape(
        folder / "SleuthWords.ttf", "(Foster Smith) and (Jane Foster).", "calt", True
    )
    assert shape(folder / "SleuthPhrases.ttf", "shall issue", "calt", True) == {(0, 7)}


SAMPLES = [
    (HERE / "../../examples/collaboration" / file).read_text()
    for file in ("before.md", "after.md")
]
PROBE = "Robust! Studies show. In order to. Very! Bottom line: go."


def individual(folder: Path, profile: str) -> None:
    """Check which marks readers see across profiles on shared text."""
    path = folder / f"Sleuth{NAMES[profile]}.ttf"
    check_terms(path, "calt", PROFILES[profile])
    want = {
        "Expanded": ["Robust", "Studies show"],
        "Audience": ["In order to", "Bottom line:"],
        "Quality": ["In order to", "Very"],
        "All": ["Robust", "Studies show", "In order to", "Very"],
    }
    got = [PROBE[i:j] for i, j in sorted(shape(path, PROBE, "calt", True))]
    assert got == want[NAMES[profile]], (profile, got)
    if profile == "default":
        phrase = "Would you like me to"
        assert shape(path, phrase, "calt", True) == {(0, len(phrase))}
        assert not shape(
            path, "as of my last cutoffs. I cannot training. xrobust", "calt", True
        )
    for text in SAMPLES:
        marks = shape(path, text, "calt", True)
        hits = analyze_text(text, pipeline=load_preset(profile))["violations"]
        expected = {(v["start"], v["end"]) for v in hits}
        print(
            profile,
            len(marks),
            len(marks & expected),
            len(expected),
            [text[i:j] for i, j in sorted(marks)],
        )
        if profile == "default":
            assert len(marks) == (19 if text == SAMPLES[0] else 0) and marks <= expected


@cache
def pipeline(profile: str) -> Pipeline:
    """Resolve the actual preset once per worker."""
    return load_preset(profile)


def compare(folder: Path, name: str, text: str) -> Counter[str]:
    """Compare unique exact spans against local rules and all violations."""
    profile = "default" if name in BATCHES or name == "v1" else name
    if name == "v1":
        path = HERE / "SleuthDefault.ttf"
    elif name in BATCHES:
        path = folder / f"Sleuth{name}.ttf"
    else:
        path = folder / f"Sleuth{NAMES[profile]}.ttf"
    hits = analyze_text(text, pipeline=pipeline(profile))["violations"]
    rules = BATCHES[name] if name in BATCHES else PROFILES[profile]
    full = set()
    local = set()
    literal = set()
    for hit in hits:
        span = (hit["start"], hit["end"])
        full.add(span)
        k = hit["rule"]
        if k == "slop_phrase" and hit["match"] not in SUBSTRINGS[k]:
            continue
        if k in ("slop_word", "slop_phrase"):
            literal.add(span)
        if k == "tone" and hit["match"] in OPENERS:
            k = "openers"
        if k in rules:
            local.add(span)
    if name == "v1":
        local = literal
    flags = shape(path, text, "calt", False)
    return Counter(
        pages=1,
        marks=len(flags),
        local=len(local),
        matched=len(flags & local),
        literal=len(literal),
        literal_matches=len(literal & flags),
        full=len(full),
        full_matches=len(flags & full),
    )


def benchmark(folder: Path, rows: list[str], name: str) -> None:
    """Run all requested comparisons on the same unmodified rows."""
    assert len(rows) == 9001
    with Pool(5) as pool:
        total = Counter()
        for result in pool.imap(partial(compare, folder, name), rows, chunksize=12):
            total.update(result)
        print(name, dict(total), flush=True)
        if name == "default":
            assert (
                total["literal_matches"] >= 7156
                and total["marks"] - total["full_matches"] <= 1076
            )


def selectable(folder: Path) -> None:
    """Check the off state and compare tags against each separate face."""
    select = folder / "SleuthSelect.ttf"
    terms = sorted(
        {t for r in PROFILES.values() for values in r.values() for t in values}
    )
    text = " ".join(f"({t})" for t in terms)
    cases = [
        PROBE,
        *SAMPLES,
        text,
        ". Certainly, yes! Absolutely! Would you like me to? In close proximity to. Robustness, preRobust, érobust, robust2. Studies believe. (Foster Smith)",
    ]
    for profile, tag in TAGS.items():
        path = folder / f"Sleuth{NAMES[profile]}.ttf"
        check_terms(select, tag, PROFILES[profile])
        for case in cases:
            assert not shape(select, case, "calt", True)
            assert shape(select, case, tag, True) == shape(path, case, "calt", True), (
                profile
            )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    print("HarfBuzz", hb.version_string())
    with TemporaryDirectory() as temp:
        batches(Path(temp))
        for profile in PROFILES:
            individual(folder, profile)
        selectable(folder)
        if len(sys.argv) > 2:
            rows = json.loads(Path(sys.argv[2]).read_text())
            selected = (
                sys.argv[3:] if len(sys.argv) > 3 else ["v1", *BATCHES, *PROFILES]
            )
            for name in selected:
                benchmark(Path(temp) if name in BATCHES else folder, rows, name)
