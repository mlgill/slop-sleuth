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

from .browser import HERE, PIPELINES, mark_features
from .findings import LABELS, WIDE, sections, summary
from .profiles import OPENERS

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
        choices: Available settings.
        selected: Initial choice for a new preview.

    Returns:
        Labeled HTML radio buttons.
    """
    return "".join(
        f'<label><input type="radio" name="sleuth-{name}" value="{choice}" id="sleuth-{name}-{choice.lower()}"'
        f"{' checked' if choice == selected else ''}>{choice}</label>"
        for choice in choices
    )


def grouped(report: AnalysisPayload, source: str) -> dict:
    """Use the reader's own single-level, source-ordered block summaries."""
    hits = report["violations"]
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
    return {
        title: (block, [hits[i - 1] for i in indices])
        for title, block, indices in groups
    }


def hover_spans(reports, source, offset):
    """Only wrap literal prose. Keep uncertain Markdown and overlaps in Findings."""
    spans = {}
    ambiguous = set()
    protected = list(code_spans(AnalysisDocument.from_text(source)))
    # Raw blocks can span blank lines. A link title can follow its reference.
    protected.extend(
        match.span()
        for match in re.finditer(
            r"<!--.*?(?:-->|\Z)|<(pre|script|style|textarea)\b.*?(?:</\1\s*>|\Z)"
            r"|<[a-z][^>]*(?:>|\Z)|\$\$.*?(?:\$\$|\Z)"
            r"|^[ \t>]*(~{3,})[^\n]*\n.*?(?:^[ \t>]*\2~*[ \t]*\r?$|\Z)",
            source,
            re.I | re.S | re.M,
        )
    )
    for name, report in reports.items():
        for hit in report["violations"]:
            marks = mark_features(source, hit)
            if not marks:
                continue
            a, b = hit["start"], hit["end"]
            # An inline span separates these words from required punctuation in WebKit.
            if source[a:b].lower() in OPENERS:
                continue
            if a < offset or any(a < end and b > start for start, end in protected):
                continue
            block_end = source.find("\n\n", b)
            block = source[
                source.rfind("\n\n", 0, a) + 1 : block_end
                if block_end >= 0
                else len(source)
            ]
            if "[" in block or "]" in block:
                continue
            line_end = source.find("\n", b)
            line = source[
                source.rfind("\n", 0, a) + 1 : line_end
                if line_end >= 0
                else len(source)
            ]
            if (
                line.startswith(("    ", "\t"))
                or any(c in line for c in "<>$@`*_\\|")
                or "://" in line
                or "www." in line.lower()
            ):
                continue
            if line.count(source[a:b]) != 1:
                continue
            rule = hit["rule"]
            label = LABELS.get(rule, rule.replace("_", " ").capitalize())
            group, tips = spans.setdefault((a, b), (marks[0], {}))
            if group != marks[0] or name in tips:
                ambiguous.add((a, b))
            tips[name] = f"{label} ({hit['penalty']})"
    safe = {}
    last = offset
    for (a, b), data in sorted(spans.items()):
        if a >= last and (a, b) not in ambiguous:
            safe[a, b] = data
            last = b
    return safe


def findings(reports: dict[str, AnalysisPayload], source: str, spans) -> str:
    """Share the actual disclosure elements across profiles, even without JavaScript."""
    if not any(r["violations"] for r in reports.values()):
        return ""
    by_profile = {name: grouped(report, source) for name, report in reports.items()}
    # All profiles split the same source, including clean blocks.
    titles = next(iter(by_profile.values()))
    opened = " open" if sum(t.startswith("Paragraph ") for t in titles) <= 5 else ""
    counts = {
        name: len(report["violations"])
        for name, report in reports.items()
        if report["violations"]
    }
    visible = " ".join(counts)
    result = [
        f'<details{opened} data-group="all" data-show="{visible}" class="sleuth-findings"><summary>'
    ]
    for name, count in counts.items():
        result.append(f'<b data-show="{name}">Findings · {count}</b>')
    result.append("</summary>")
    for title in titles:
        labels, lists, profiles, flat = [], [], [], []
        for name, groups in by_profile.items():
            block, hits = groups[title]
            if not hits:
                continue
            profiles.append(name)
            labels.append(f'<span data-show="{name}">{summary(title, block)}</span>')
            rows = []
            covered = {"all", "ss01", "ss02"}
            for hit in hits:
                rule = hit["rule"]
                label = LABELS.get(rule, rule.replace("_", " ").capitalize())
                match = " ".join(hit["match"].split())
                detail = (
                    ""
                    if rule in WIDE and rule != "phrase_reuse"
                    else f" · {escape(match)}"
                )
                text = f"{escape(label)} ({hit['penalty']}){detail}"
                span = spans.get((hit["start"], hit["end"]))
                attr = ""
                if span and span[1].get(name) == f"{label} ({hit['penalty']})":
                    attr = f' class="row-{span[0]}"'
                    covered.intersection_update(("all", span[0]))
                else:
                    covered.clear()
                rows.append(f"<li{attr}>{text}</li>")
            flat.extend(f"flat-{name.lower()}-{tag}" for tag in sorted(covered))
            lists.append(f'<ul data-show="{name}">{"".join(rows)}</ul>')
        if profiles:
            result.append(
                f'<details data-group="{escape(title)}" class="{" ".join(flat)}" data-show="{" ".join(profiles)}"><summary>{"".join(labels)}</summary>{"".join(lists)}</details>'
            )
            if flat:
                result.append(f'<div class="sleuth-flat">{"".join(labels)}</div>')
    return "".join(result) + "</details>"


def panel(report: AnalysisPayload) -> str:
    """Show the weighted score alongside raw penalty magnitudes and their rate.

    Args:
        report: One pipeline's result.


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
        '<strong class="sleuth-help" data-tip="Overall writing score from 0 to 100, based on the detected patterns, their penalties and document length. Higher is better.">'
        f"{report['score']}/100</strong> {words} words · "
        '<span class="sleuth-help" data-tip="Total penalty points for the detected writing patterns under the selected scoring profile.">'
        f"{points} penalty {'point' if points == 1 else 'points'}</span>{rate}"
    )


def main() -> None:
    """Read UTF-8 Markdown on stdin and write the augmented preview to stdout."""
    source = sys.stdin.buffer.read().decode("utf-8")
    prefix = PREFIX.match(source)
    assert prefix is not None  # Even a file without metadata has an empty prefix.
    offset = prefix.end()
    scores = {
        name: analyze_text(source, pipeline=pipeline)
        for name, pipeline in PIPELINES.items()
    }
    spans = {}
    reports = "".join(
        f'<div data-show="{name}" class="sleuth-score-panel">{panel(report)}</div>'
        for name, report in scores.items()
    )
    if (
        next(iter(scores.values()))["word_count"]
        >= DEFAULT_HYPERPARAMETERS.short_text_word_count
    ):
        spans = hover_spans(scores, source, offset)
        reports += findings(scores, source, spans)
    # Escape plus signs so Apex cannot interpret ++ as inserted text.
    data = base64.b64encode((HERE / "SlopSleuthWeighted.ttf").read_bytes()).decode(
        "ascii"
    )
    url = "data:font/ttf;base64," + data.replace("+", "%2B").replace("=", "%3D")
    # Keep each disclosure intact while its metrics appear as plain text.
    flat = ",\n".join(
        f"#sleuth-review:not(:has(summary:focus-visible)):has(#sleuth-score-{name.lower()}:checked):has(#sleuth-font-{mode}:checked) .flat-{name.lower()}-{tag}"
        for name in scores
        for mode, tag in (("default", "ss01"), ("quality", "ss02"), ("all", "all"))
    )
    style = (
        '<style>\n@font-face{font-family:"Slop Sleuth - Weighted";src:url('
        + url
        + ")}\n"
        + (HERE / "marked.css").read_text()
        + "\n@media screen and (hover:hover) and (pointer:fine) {\n"
        + flat
        + " { display:none; }\n"
        + flat.replace(",\n", " + .sleuth-flat,\n")
        + " + .sleuth-flat { display:block; }\n}"
        + "\n</style>\n\n"
    )
    block = (
        '<div id="sleuth-review">'
        f"""<div><b class="sleuth-help" data-tip="Default flags stock wording, while Quality flags wordiness, clichés and redundancy. All combines both.">Font marks</b>{radios("font", ["Default", "Quality", "All"], "All")}</div>"""
        f"""<div><b class="sleuth-help" data-tip="Baseline uses standard penalties. Casual gives wordy phrases one point each. Professional gives them two for work email. Leadership flags repeated passages sooner.">Scoring</b>{radios("score", list(PIPELINES), "Baseline")}</div>"""
        f"{reports}</div>"
    )
    separator = "\n\n" if offset and source[:offset] != "\ufeff" else ""
    parts = [source[:offset], separator, style, block, "\n\n"]
    for (a, b), (group, tips) in spans.items():
        active = " ".join("has-" + name.lower() for name in tips)
        attrs = " ".join(f'data-{k.lower()}="{escape(v)}"' for k, v in tips.items())
        parts.extend(
            (
                source[offset:a],
                f'<span class="sleuth-hit {group} {active}" {attrs}>',
                source[a:b],
                "</span>",
            )
        )
        offset = b
    parts.append(source[offset:])
    preview = "".join(parts)
    sys.stdout.buffer.write(preview.encode("utf-8"))


if __name__ == "__main__":
    if sys.argv[1:] == ["--setup"]:
        import shlex

        print("Run Command")
        print(
            shlex.join([sys.executable, "-B", "-m", "slop_sleuth_reader.font.marked"])
        )
        print("\nInsert JavaScript File")
        print(HERE / "marked.js")
    else:
        main()
