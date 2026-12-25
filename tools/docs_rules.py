"""Generate the rule library docs — one page per rule plus an index.

This helper introspects each rule class listed in
:mod:`slop_sleuth.rules.catalog`, parses its module docstring for the
common ``Objective`` / ``Example Rule Violations`` / ``Example
Non-Violations`` / ``Severity`` sections, pulls default config values out
of ``assets/default.jsonl``, and writes one Markdown page per rule under
``docs/rules/`` plus an ``index.md`` overview that links to them.
"""

from __future__ import annotations

import argparse
import inspect
import json
import re
import shutil
from dataclasses import dataclass
from importlib import import_module
from importlib.resources import files
from pathlib import Path
from typing import Any, TypeAlias

from slop_sleuth.rules.base import Rule
from slop_sleuth.rules.catalog import (
    ALL_RULE_PATHS,
    DEFAULT_RULE_PATHS,
    WRITING_QUALITY_RULE_PATHS,
)
from slop_sleuth.rules.registry import resolve_rule_type, rule_type_name

RulePath: TypeAlias = str
ConfigMap: TypeAlias = dict[str, Any]

_REPO_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_OUTPUT_DIR = _REPO_ROOT / "docs" / "rules"
_REPO_SOURCE_URL = "https://github.com/mlgill/slop-sleuth/blob/main"
_KNOWN_SECTIONS: frozenset[str] = frozenset(
    {
        "_summary",
        "Objective",
        "Severity",
        "Example Rule Violations",
        "Example Non-Violations",
    }
)
_LEVEL_ORDER: tuple[str, ...] = ("word", "sentence", "paragraph", "passage")
_LEVEL_LABEL: dict[str, str] = {
    "word": "Word",
    "sentence": "Sentence",
    "paragraph": "Paragraph",
    "passage": "Passage",
}
_LEVEL_BLURB: dict[str, str] = {
    "word": (
        "Single-token checks. These are the cheapest rules and fire on "
        "individual AI-associated words."
    ),
    "sentence": (
        "One sentence at a time. Catches canned phrases, disclosures, tone "
        "markers, and templated pivots."
    ),
    "paragraph": (
        "Adjacent-line structure. Catches bullet runs, blockquotes, "
        "horizontal rules, and listicle layouts."
    ),
    "passage": (
        "Whole-document signals. Catches rhythm, density, and repetition "
        "across the full text."
    ),
}
_CAMEL_SPLIT_RE = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")


@dataclass(frozen=True)
class Example:
    """One parsed docstring example with its inline rationale."""

    text: str
    note: str


@dataclass(frozen=True)
class ExtraSection:
    """A free-form ``Heading: body`` section lifted from a rule docstring."""

    title: str
    body: str


@dataclass(frozen=True)
class ParsedDocstring:
    """Structured view of a rule module's docstring sections."""

    summary: str
    objective: str
    example_violations: tuple[Example, ...]
    example_non_violations: tuple[Example, ...]
    severity: str
    extras: tuple[ExtraSection, ...]


@dataclass(frozen=True)
class RuleDoc:
    """Everything the template needs to render one rule page."""

    rule_type: type[Rule[Any]]
    dotted_path: RulePath
    source_path: Path
    relative_source_path: Path
    parsed: ParsedDocstring
    defaults: ConfigMap
    slug: str
    title: str


def _load_default_configs() -> dict[str, ConfigMap]:
    """Return default config dicts keyed by the fully-qualified rule path.

    Reads every packaged preset JSONL so each rule's seeded config can be
    surfaced on its docs page, regardless of which preset registers it.
    """
    configs: dict[str, ConfigMap] = {}
    for asset_name in ("casual.jsonl", "default.jsonl", "writing_quality.jsonl"):
        raw_text = (
            files("slop_sleuth.rules")
            .joinpath(f"assets/{asset_name}")
            .read_text(encoding="utf-8")
        )
        for line in raw_text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            payload = json.loads(stripped)
            if payload == {"prose_only": True}:
                continue
            configs[rule_type_name(resolve_rule_type(payload["rule_type"]))] = dict(
                payload["config"]
            )
    return configs


def _dedent_lines(lines: list[str]) -> list[str]:
    """Drop common leading whitespace from a block of docstring lines."""
    stripped_for_indent = [line for line in lines if line.strip()]
    if not stripped_for_indent:
        return lines
    indent = min(len(line) - len(line.lstrip(" ")) for line in stripped_for_indent)
    return [line[indent:] if line.strip() else "" for line in lines]


def _split_sections(docstring: str) -> dict[str, list[str]]:
    """Split a rule docstring into labeled sections.

    A section header is any zero-indent line matching ``Title: remainder``
    where the title starts with a capital letter. Subsequent indented or
    continuation lines accumulate under that title.
    """
    lines = docstring.splitlines()
    sections: dict[str, list[str]] = {"_summary": []}
    current = "_summary"
    header_pattern = re.compile(r"^([A-Z][A-Za-z][A-Za-z &\-]*?):\s*(.*)$")
    for raw_line in lines:
        match = header_pattern.match(raw_line)
        if match and not raw_line.startswith(" "):
            current = match.group(1).strip()
            remainder = match.group(2).strip()
            sections[current] = [remainder] if remainder else []
            continue
        sections.setdefault(current, []).append(raw_line)
    return sections


def _join_paragraph(lines: list[str]) -> str:
    """Collapse a dedented multi-line block into a single paragraph."""
    dedented = _dedent_lines(lines)
    cleaned = [line.strip() for line in dedented if line.strip()]
    return " ".join(cleaned)


def _parse_examples(lines: list[str]) -> tuple[Example, ...]:
    """Parse ``- primary\\n  note`` example pairs into ``Example`` records."""
    dedented = _dedent_lines(lines)
    examples: list[tuple[str, list[str]]] = []
    for raw_line in dedented:
        if raw_line.startswith("- "):
            examples.append((raw_line[2:].strip(), []))
        elif raw_line.strip() and examples:
            examples[-1][1].append(raw_line.strip())
    return tuple(
        Example(text=primary, note=" ".join(notes).strip())
        for primary, notes in examples
    )


def _parse_docstring(docstring: str) -> ParsedDocstring:
    """Parse the shared rule docstring format into structured fields."""
    sections = _split_sections(docstring)
    summary = _join_paragraph(sections.get("_summary", []))
    objective = _join_paragraph(sections.get("Objective", []))
    severity = _join_paragraph(sections.get("Severity", []))
    example_violations: tuple[Example, ...] = ()
    example_non_violations: tuple[Example, ...] = ()
    extras: list[ExtraSection] = []
    for key, lines in sections.items():
        if key == "Example Rule Violations":
            example_violations = _parse_examples(lines)
        elif key == "Example Non-Violations":
            example_non_violations = _parse_examples(lines)
        elif key in _KNOWN_SECTIONS:
            continue
        else:
            body = _join_paragraph(lines)
            if body:
                extras.append(ExtraSection(title=key, body=body))
    return ParsedDocstring(
        summary=summary,
        objective=objective,
        example_violations=example_violations,
        example_non_violations=example_non_violations,
        severity=severity,
        extras=tuple(extras),
    )


def _slug(name: str) -> str:
    """Build a stable anchor slug from any name."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _rule_title(rule_type: type[Rule[Any]]) -> str:
    """Return a human-readable title derived from the class name."""
    class_name = rule_type.__name__
    trimmed = class_name[:-4] if class_name.endswith("Rule") else class_name
    return _CAMEL_SPLIT_RE.sub(" ", trimmed)


def _rule_slug(rule_type: type[Rule[Any]]) -> str:
    """Return a stable unique slug derived from the class name."""
    class_name = rule_type.__name__
    trimmed = class_name[:-4] if class_name.endswith("Rule") else class_name
    return _slug(_CAMEL_SPLIT_RE.sub("-", trimmed))


def _load_rule_doc(dotted_path: str, defaults: dict[str, ConfigMap]) -> RuleDoc:
    """Import one rule class and gather everything needed to render it."""
    module_name, _, class_name = dotted_path.rpartition(".")
    module = import_module(module_name)
    rule_type = getattr(module, class_name)
    source_path = Path(inspect.getsourcefile(module) or module.__file__ or "")
    relative_source_path = source_path.resolve().relative_to(_REPO_ROOT)
    parsed = _parse_docstring(module.__doc__ or "")
    return RuleDoc(
        rule_type=rule_type,
        dotted_path=dotted_path,
        source_path=source_path,
        relative_source_path=relative_source_path,
        parsed=parsed,
        defaults=defaults.get(dotted_path, {}),
        slug=_rule_slug(rule_type),
        title=_rule_title(rule_type),
    )


def _group_by_level(docs: list[RuleDoc]) -> dict[str, list[RuleDoc]]:
    """Group rule docs by level and preserve catalog order within each group."""
    groups: dict[str, list[RuleDoc]] = {}
    for doc in docs:
        groups.setdefault(doc.rule_type.level.value, []).append(doc)
    return groups


def render_rule_page(doc: RuleDoc) -> str:
    """Render a single rule's standalone Markdown page."""
    source_url = f"{_REPO_SOURCE_URL}/{doc.relative_source_path.as_posix()}"
    summary = doc.parsed.summary or doc.parsed.objective or ""

    lines = [f"# {doc.title}", "", summary, "", f"[Python source]({source_url})", ""]
    for heading, examples in (
        ("Flagged", doc.parsed.example_violations),
        ("Not flagged", doc.parsed.example_non_violations),
    ):
        if examples:
            lines.extend([f"## {heading}", ""])
            for item in examples:
                lines.append(f"- `{item.text}` {item.note}".rstrip())
            lines.append("")
    if doc.parsed.severity:
        lines.extend(["## Severity", "", doc.parsed.severity, ""])
    for extra in doc.parsed.extras:
        lines.extend([f"## {extra.title}", "", extra.body, ""])
    lines.extend(
        [
            "## Casual configuration"
            if doc.dotted_path.endswith(".SubstantialProseStyleRule")
            else "## Default configuration",
            "",
            *[f"- `{key}` = `{value}`" for key, value in doc.defaults.items()],
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def render_index_page(docs: list[RuleDoc]) -> str:
    """Render the rule library overview page with per-level card grids."""
    groups = _group_by_level(docs)
    total = len(docs)
    default_count = sum(1 for doc in docs if doc.dotted_path in DEFAULT_RULE_PATHS)
    optional_count = sum(
        1 for doc in docs if doc.dotted_path in WRITING_QUALITY_RULE_PATHS
    )
    profile_count = total - default_count - optional_count
    header = [
        "---",
        "icon: lucide/list-checks",
        "title: Rule library",
        "description: Catalog of the rules that Slop Sleuth runs on every check.",
        "---",
        "",
        "# Rule library",
        "",
        "Slop Sleuth ships a pipeline of small, independently scored rules. "
        "Each rule targets one formulaic pattern, flags the exact matching "
        "spans, and contributes a penalty toward the final score.",
        "",
        f"The library lists **{total} rules** across four scopes — "
        f"**{default_count}** in the default `ai_slop` pipeline, "
        f"**{optional_count}** in the opt-in `writing_quality` preset, and "
        f"**{profile_count}** additional rule for audience profiles. "
        "Select a rule to read the full rule page, including example "
        "violations, default thresholds, and a link to the source file.",
        "",
    ]
    body: list[str] = []
    for level in _LEVEL_ORDER:
        level_docs = groups.get(level)
        if not level_docs:
            continue
        body.append(f"## {_LEVEL_LABEL[level]} rules")
        body.append("")
        body.append(_LEVEL_BLURB[level])
        body.append("")
        for doc in level_docs:
            body.append(f"- [{doc.title}]({doc.slug}.md)")
        body.append("")
    return "\n".join(header + body).rstrip() + "\n"


def _reset_output_dir(output_dir: Path) -> None:
    """Remove the generated rule directory so stale pages are cleaned up."""
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)


def build_rule_docs() -> list[RuleDoc]:
    """Return parsed rule docs for every rule in the catalog.

    Includes both the default ``ai_slop`` preset and the opt-in
    ``writing_quality`` preset so each registered rule gets a generated
    page.
    """
    defaults = _load_default_configs()
    return [_load_rule_doc(path, defaults) for path in ALL_RULE_PATHS]


def nav_entries(docs: list[RuleDoc]) -> list[dict[str, Any]]:
    """Return a TOML-friendly nav structure for the rule library."""
    groups = _group_by_level(docs)
    entries: list[dict[str, Any]] = [{"Overview": "rules/index.md"}]
    for level in _LEVEL_ORDER:
        level_docs = groups.get(level)
        if not level_docs:
            continue
        children: list[dict[str, str]] = [
            {doc.title: f"rules/{doc.slug}.md"} for doc in level_docs
        ]
        entries.append({f"{_LEVEL_LABEL[level]} rules": children})
    return entries


def main() -> None:
    """Write the rule index and one page per rule to the docs tree."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=_DEFAULT_OUTPUT_DIR,
        help="Directory that will contain the generated rule pages.",
    )
    args = parser.parse_args()

    docs = build_rule_docs()
    _reset_output_dir(args.output_dir)

    index_path = args.output_dir / "index.md"
    index_path.write_text(render_index_page(docs), encoding="utf-8")
    for doc in docs:
        (args.output_dir / f"{doc.slug}.md").write_text(
            render_rule_page(doc), encoding="utf-8"
        )
    print(f"wrote {len(docs)} rule pages and an index to {args.output_dir}")


if __name__ == "__main__":  # pragma: no cover
    main()
