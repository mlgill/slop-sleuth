# /// script
# requires-python = ">=3.11"
# dependencies = ["slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Insert a review panel into Marked's preview stream without rewriting Markdown."""

import re
import sys
from bisect import bisect_right
from html import escape

from slop_sleuth import analyze_text
from slop_sleuth.config import DEFAULT_HYPERPARAMETERS
from slop_sleuth.document import AnalysisDocument
from slop_sleuth.models import AnalysisPayload
from slop_sleuth.rules.prose import prose_text
from slop_sleuth_reader.pair import LABELS, WIDE

from .browser import PIPELINES

# Leave the BOM, leading comments and metadata in front of the HTML block.
PREFIX = re.compile(
    r"\A\ufeff?(?:<!--.*?-->[ \t]*(?:\r?\n|\Z)(?:[ \t]*\r?\n)*)*+"
    r"(?:---[ \t]*\r?\n.*?^(?:---|\.\.\.)[ \t]*(?:\r?\n|\Z)"
    r"|\+\+\+[ \t]*\r?\n.*?^\+\+\+[ \t]*(?:\r?\n|\Z)"
    r"|(?:\w[\w -]*:|%)[^\n]*(?:\n(?:\w[\w -]*:|%|[ \t])[^\n]*)*"
    r"(?:\n(?=\r?$)|\Z))?",
    re.MULTILINE | re.DOTALL,
)


def radios(name: str, choices: list[str], selected: str) -> str:
    """Render one control group.

    Args:
        name: Group identifier.
        choices: Fixed labels from the experiment.
        selected: Initial choice for a new preview.

    Returns:
        Labeled HTML radio buttons.
    """
    return "".join(
        f'<label><input type="radio" name="sleuth-{name}" value="{choice}"'
        f"{' checked' if choice == selected else ''}>{choice}</label>"
        for choice in choices
    )


def findings(report: AnalysisPayload, headings: list[re.Match[str]]) -> str:
    """Group findings by source position under a single disclosure.

    Args:
        report: Full analysis of the original input.
        headings: Markdown headings outside metadata and code.

    Returns:
        HTML for nonempty groups in reading order, with aggregate checks first.
    """
    hits = report["violations"]
    if not hits:
        return ""
    titles = [
        "Document-wide",
        "Opening" if headings else "Text",
        *(h[1].strip() for h in headings),
    ]
    starts = [h.start() for h in headings]
    groups: list[list[str]] = [[] for _ in titles]
    for hit in sorted(hits, key=lambda item: item["start"]):
        rule = hit["rule"]
        index = 0 if rule in WIDE else 1 + bisect_right(starts, hit["start"])
        label = LABELS[rule] if rule in LABELS else rule.replace("_", " ").capitalize()
        match = " ".join(hit["match"].replace("_", " ").split())
        detail = (
            "" if rule in WIDE and rule != "phrase_reuse" else f" · {escape(match)}"
        )
        groups[index].append(f"<li>{escape(label)} ({hit['penalty']}){detail}</li>")
    body = "".join(
        f"<b>{escape(title)}</b><ul>{''.join(items)}</ul>"
        for title, items in zip(titles, groups, strict=True)
        if items
    )
    count = len(hits)
    noun = "finding" if count == 1 else "findings"
    return f"<details><summary>{count} {noun}</summary>{body}</details>"


def panel(report: AnalysisPayload, headings: list[re.Match[str]]) -> str:
    """Show the weighted score alongside raw penalty magnitudes and their rate.

    Args:
        report: One pipeline's result.
        headings: Section boundaries in the input.

    Returns:
        Score and findings HTML, omitting unreliable metrics on short drafts.
    """
    words = report["word_count"]
    minimum = DEFAULT_HYPERPARAMETERS.short_text_word_count
    if words < minimum:
        return f"{words} {'word' if words == 1 else 'words'} · Scoring starts at {minimum} words"
    points = abs(report["total_penalty"])
    rate = (
        f" · {100 * points / words:.1f} penalty points per 100 words"
        if words >= 20
        else ""
    )
    return (
        f"<strong>{report['score']}/100</strong> {words} words · "
        f"{points} penalty {'point' if points == 1 else 'points'}{rate}"
        + findings(report, headings)
    )


def main() -> None:
    """Read UTF-8 Markdown on stdin and write the augmented preview to stdout."""
    source = sys.stdin.buffer.read().decode("utf-8")
    prefix = PREFIX.match(source)
    assert prefix is not None  # Even a file without metadata has an empty prefix.
    offset = prefix.end()
    prose = prose_text(AnalysisDocument.from_text(source))
    headings = list(re.compile(r"(?m)^ {0,3}#{1,6}[ \t]+(.+)").finditer(prose, offset))
    reports = "".join(
        f'<div data-score="{name}">{panel(analyze_text(source, pipeline=pipeline), headings)}</div>'
        for name, pipeline in PIPELINES.items()
    )
    block = (
        '<div id="sleuth-review">'
        f"<div><b>Font marks</b>{radios('font', ['Default', 'Quality', 'All'], 'All')}</div>"
        f"<div><b>Scoring</b>{radios('score', list(PIPELINES), 'Baseline')}</div>"
        f"{reports}</div>"
    )
    separator = "\n\n" if offset and source[:offset] != "\ufeff" else ""
    preview = source[:offset] + separator + block + "\n\n" + source[offset:]
    sys.stdout.buffer.write(preview.encode("utf-8"))


if __name__ == "__main__":
    main()
