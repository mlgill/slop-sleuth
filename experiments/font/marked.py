"""Insert a review panel into Marked's preview stream without rewriting Markdown."""

import base64
import re
import sys
from html import escape

from slop_sleuth import analyze_text
from slop_sleuth.annotations import _paragraphs
from slop_sleuth.config import DEFAULT_HYPERPARAMETERS
from slop_sleuth.document import AnalysisDocument
from slop_sleuth.models import AnalysisPayload
from slop_sleuth.rules.prose import code_spans, prose_text
from slop_sleuth_reader.pair import LABELS, WIDE, sections, summary

from .browser import HERE, PIPELINES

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
        f'<label><input type="radio" name="sleuth-{name}" value="{choice}" id="sleuth-{name}-{choice.lower()}"'
        f"{' checked' if choice == selected else ''}>{choice}</label>"
        for choice in choices
    )


def findings(report: AnalysisPayload, source: str) -> str:
    """Use the reader's own single-level, source-ordered block summaries."""
    hits = report["violations"]
    if not hits:
        return ""
    doc = AnalysisDocument.from_text(source)
    located = []
    for hit in hits:
        start = hit["start"]
        if (
            hit["rule"] in WIDE
            or not isinstance(start, int)
            or not 0 <= start < len(source)
        ):
            start = None
        located.append({**hit, "start": start})
    groups = sections(
        source,
        {
            "findings": located,
            "paragraphs": _paragraphs(prose_text(doc), located),
            "exclusions": [{"start": a, "end": b} for a, b in code_spans(doc)],
        },
    )
    opened = (
        " open"
        if sum(title.startswith("Paragraph ") for title, _, _ in groups) <= 5
        else ""
    )
    result = [
        f'<details{opened} data-group="all" class="sleuth-findings"><summary><b>Findings · {len(hits)}</b></summary>'
    ]
    for title, block, indices in groups:
        if not indices:
            continue
        rows = []
        for i in indices:
            hit = hits[i - 1]
            rule = hit["rule"]
            label = LABELS.get(rule, rule.replace("_", " ").capitalize())
            match = " ".join(hit["match"].split())
            detail = (
                "" if rule in WIDE and rule != "phrase_reuse" else f" · {escape(match)}"
            )
            rows.append(f"<li>{escape(label)} ({hit['penalty']}){detail}</li>")
        result.append(
            f"<details data-group='{escape(title)}'><summary>{summary(title, block)}</summary><ul>{''.join(rows)}</ul></details>"
        )
    return "".join(result) + "</details>"


def panel(report: AnalysisPayload, source: str) -> str:
    """Show the weighted score alongside raw penalty magnitudes and their rate.

    Args:
        report: One pipeline's result.
        source: Original Markdown input.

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
        + findings(report, source)
    )


def main() -> None:
    """Read UTF-8 Markdown on stdin and write the augmented preview to stdout."""
    source = sys.stdin.buffer.read().decode("utf-8")
    prefix = PREFIX.match(source)
    assert prefix is not None  # Even a file without metadata has an empty prefix.
    offset = prefix.end()
    reports = "".join(
        f'<div data-score="{name}" class="sleuth-score-panel" id="sleuth-panel-{name.lower()}">{panel(analyze_text(source, pipeline=pipeline), source)}</div>'
        for name, pipeline in PIPELINES.items()
    )
    # Escape plus signs so Apex cannot interpret ++ as inserted text.
    data = base64.b64encode((HERE / "SlopSleuthWeighted.ttf").read_bytes()).decode(
        "ascii"
    )
    url = "data:font/ttf;base64," + data.replace("+", "%2B").replace("=", "%3D")
    style = (
        '<style>\n@font-face{font-family:"Slop Sleuth - Weighted";src:url('
        + url
        + ")}\n"
        + (HERE / "marked.css").read_text()
        + "\n</style>\n\n"
    )
    block = (
        '<div id="sleuth-review">'
        f"<div><b>Font marks</b>{radios('font', ['Default', 'Quality', 'All'], 'All')}</div>"
        f"<div><b>Scoring</b>{radios('score', list(PIPELINES), 'Baseline')}</div>"
        f"{reports}</div>"
    )
    separator = "\n\n" if offset and source[:offset] != "\ufeff" else ""
    preview = source[:offset] + separator + style + block + "\n\n" + source[offset:]
    sys.stdout.buffer.write(preview.encode("utf-8"))


if __name__ == "__main__":
    main()
