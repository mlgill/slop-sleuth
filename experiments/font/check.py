# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Check the shipped font and optionally compare newspaper spans to Sleuth."""

import json
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import uharfbuzz as hb

from slop_sleuth import analyze_text
from slop_sleuth.rules.sentence.slop_phrase import _SLOP_PHRASES_LITERAL
from slop_sleuth.rules.word.slop_word import _ALL_SLOP_WORDS

HERE = Path(__file__).resolve().parent
FONT = hb.Font(hb.Face((HERE / "SleuthDefault.ttf").read_bytes()))
FLAGS = {
    i for i in range(FONT.face.glyph_count) if FONT.glyph_to_string(i).endswith(".flag")
}
Span = tuple[int, int]


def shape(text: str, enabled: bool) -> hb.Buffer:
    """Shape one source string as a left-to-right English run."""
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction, buf.script, buf.language = "ltr", "Latn", "en"
    hb.shape(FONT, buf, {"calt": enabled})
    return buf


def marks(text: str) -> set[Span]:
    """Group adjacent flagged character offsets into half-open spans."""
    offsets = {g.cluster for g in shape(text, True).glyph_infos if g.codepoint in FLAGS}
    starts = sorted(i for i in offsets if i - 1 not in offsets)
    ends = sorted(i + 1 for i in offsets if i + 1 not in offsets)
    return set(zip(starts, ends, strict=True))


def compare(text: str) -> Counter[str]:
    """Compare exact spans with recorded default violations on one source."""
    hits = analyze_text(text)["violations"]
    words = {(v["start"], v["end"]) for v in hits if v["rule"] == "slop_word"}
    phrases = {
        (v["start"], v["end"])
        for v in hits
        if v["rule"] == "slop_phrase" and v["match"] in _SLOP_PHRASES_LITERAL
    }
    full = {(v["start"], v["end"]) for v in hits}
    flags = marks(text)
    counts = Counter(
        pages=1,
        findings=len(hits),
        marks=len(flags),
        matched_findings=sum((v["start"], v["end"]) in flags for v in hits),
        words=len(words),
        word_matches=len(words & flags),
        phrases=len(phrases),
        phrase_matches=len(phrases & flags),
    )
    for name, expected in (("literal", words | phrases), ("full", full)):
        counts[name + "_tp"] = len(flags & expected)
        counts[name + "_fp"] = len(flags - expected)
        counts[name + "_fn"] = len(expected - flags)
    return counts


def check() -> None:
    """Check whole terms, near misses, advances and the public revision."""
    assert not marks("preRobust _robust robust2 robustness xin summary in summaryX")
    for term in _ALL_SLOP_WORDS + _SLOP_PHRASES_LITERAL:
        text = f"({term}), {term.upper()}! {term}2"
        n = len(term)
        assert marks(text) == {(1, n + 1), (n + 4, 2 * n + 4)}, term
        off, on = shape(text, False), shape(text, True)
        assert not any(g.codepoint in FLAGS for g in off.glyph_infos)
        assert [p.x_advance for p in off.glyph_positions] == [
            p.x_advance for p in on.glyph_positions
        ], term
    for file in ("before.md", "after.md"):
        text = (HERE / "../../examples/collaboration" / file).read_text()
        counts = compare(text)
        print(file, dict(counts))
        assert counts["literal_fp"] == counts["literal_fn"] == 0


if __name__ == "__main__":
    print("HarfBuzz", hb.version_string())
    check()
    if len(sys.argv) > 1:
        rows = json.loads(Path(sys.argv[1]).read_text())
        total = Counter()
        with Pool(4) as workers:
            for result in workers.imap(compare, rows, chunksize=16):
                total.update(result)
        print(dict(total))
