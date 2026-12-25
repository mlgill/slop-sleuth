"""Regression checks for the live Marked preprocessor entry point."""

import re
import subprocess
import sys
from pathlib import Path

import pytest
from slop_sleuth_reader.font.browser import PIPELINES

from slop_sleuth import analyze_text

ROOT = Path(__file__).resolve().parents[1]


def preview(source: bytes) -> bytes:
    return subprocess.run(
        [sys.executable, "-m", "slop_sleuth_reader.font.marked"],
        cwd=ROOT,
        input=source,
        check=True,
        capture_output=True,
    ).stdout


@pytest.mark.parametrize("sample", ["library-workshop", "collaboration"])
@pytest.mark.parametrize("revision", ["before", "after"])
def test_scores_and_source(sample, revision):
    source = (ROOT / "examples" / sample / f"{revision}.md").read_bytes()
    result = preview(source)
    body = result.split(b"</div>\n\n", 1)[1]
    assert (
        re.sub(rb'<span class="sleuth-hit [^>]*>(.*?)</span>', rb"\1", body) == source
    )
    assert result.count(b'id="sleuth-review"') == 1
    scores = [int(s) for s in re.findall(rb"<strong[^>]*>(\d+)/100", result)]
    assert scores == [
        analyze_text(source.decode(), pipeline=p)["score"] for p in PIPELINES.values()
    ]
    assert result.count(b'name="sleuth-font"') == 3
    assert result.count(b'name="sleuth-score"') == 4
    if revision == "after":
        assert b"<details" not in result


def test_edit_revert_and_group_order():
    source = (ROOT / "examples/library-workshop/before.md").read_bytes()
    first = preview(source)
    edited = preview(source.replace(b"robust", b"sturdy"))
    assert [int(s) for s in re.findall(rb"<strong[^>]*>(\d+)/100", edited)] == [
        42,
        54,
        37,
        29,
    ]
    assert b"Paragraph 4" in first and b"Paragraph 4" not in edited
    assert first == preview(source)
    leadership = first.split(b'data-group="all"', 1)[1]
    assert first.count(b'data-group="all"') == 1
    assert first.count(b'data-group="Paragraph 1"') == 1
    assert leadership.index(b"Document-wide") < leadership.index(b"Paragraph 1")
    assert b"Heading 1" not in leadership
    assert b"Paragraph 3" not in leadership


def test_findings_close_only_after_five_paragraphs_excluding_heading():
    paragraph = b"We built a robust bridge for the children at the library.\n\n"
    short = b"# Workshop\n\n" + paragraph * 5
    assert b'<details open data-group="all"' in preview(short)
    assert b'<details data-group="all"' in preview(short + paragraph)


def test_marked_keeps_code_links_and_repeated_matches_intact():
    prose = b"The engineers built a robust bridge for our local workshop."
    protected = b"`robust` [robust](https://example.org/robust)\n\nrobust and robust"
    protected += b'\n\n<!-- hidden\nrobust\n-->\n\n[ref]: /page\n  "robust"'
    protected += b"\n\n<pre>\n\nrobust\n\n</pre>"
    protected += b"\n\n$$\nA robust bridge\n$$\n\nwww.robust.com\n\nrobust@example.org"
    protected += b"\n\nHello. Absolutely the glue was still wet."
    protected += b"\n\n~~~text\nA robust bridge\n~~~"
    result = preview(prose + b"\n\n" + protected)
    assert result.endswith(protected)
    assert b">robust</span> bridge" in result
    assert b"<li>Vague word (-2) " in result


def test_marked_keeps_both_rules_in_findings_when_one_phrase_has_two_penalties():
    workshop = (ROOT / "examples/library-workshop/before.md").read_bytes()
    page = preview(b"A game-changing development.\n\n" + workshop)
    assert b">game-changing</span>" not in page
    casual = page.split(b'<ul data-show="Casual">', 1)[1].split(b"</ul>", 1)[0]
    assert sorted(
        re.findall(rb"<li>[^<]+?\((-\d+)\) [^<]*game-changing</li>", casual)
    ) == [b"-1", b"-2"]
