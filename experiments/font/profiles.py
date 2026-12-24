# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Compile local Sleuth patterns into independent or selectable Literata faces."""

import sys
from copy import copy
from html import escape
from pathlib import Path
from shutil import copyfile
from string import ascii_lowercase, ascii_uppercase
from typing import TypeAlias

from build import HERE, annotate
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from slop_sleuth.rules.presets import PRESET_CHOICES, load_preset
from slop_sleuth.rules.sentence.ai_disclosure import (
    _AI_DISCLOSURE_COMPLEX_PATTERNS,
    _AI_DISCLOSURE_LITERALS,
)
from slop_sleuth.rules.sentence.cliche_phrase import _CLICHE_PHRASES
from slop_sleuth.rules.sentence.foreign_phrase import _FOREIGN_BY_PHRASE
from slop_sleuth.rules.sentence.over_explanation import _OVER_EXPLANATION_PHRASES
from slop_sleuth.rules.sentence.redundant_pair import _REDUNDANT_PAIRS
from slop_sleuth.rules.sentence.slop_phrase import _SLOP_PHRASES_LITERAL
from slop_sleuth.rules.sentence.throat_clearing import _THROAT_CLEARING_PHRASES
from slop_sleuth.rules.sentence.tone_marker import (
    _FALSE_NARRATIVITY_LITERALS,
    _META_COMM_LITERALS,
    _SENTENCE_OPENER_PATTERNS,
)
from slop_sleuth.rules.sentence.verbose_phrase import _VERBOSE_BY_PHRASE
from slop_sleuth.rules.sentence.weasel_phrase import _WEASEL_LITERALS
from slop_sleuth.rules.word.ecstatic_adjective import _ECSTATIC_TERMS
from slop_sleuth.rules.word.pretentious_word import _PRETENTIOUS_BY_WORD
from slop_sleuth.rules.word.qualifier_word import _QUALIFIER_TERMS
from slop_sleuth.rules.word.slop_word import _ALL_SLOP_WORDS

# The only two disclosure regexes have five finite alternatives.
DISCLOSURES = (
    "as of my cutoff",
    "as of my last cutoff",
    "as of my knowledge cutoff",
    "i'm just a ai",
    "i'm just an ai",
)
OPENERS = ("certainly", "absolutely")
assert all(
    any(p.fullmatch(t) for p in _AI_DISCLOSURE_COMPLEX_PATTERNS) for t in DISCLOSURES
)
assert all(
    p.fullmatch(f"{stop} {word}{end}")
    for word, p in zip(OPENERS, _SENTENCE_OPENER_PATTERNS, strict=True)
    for stop in ".!?"
    for end in ",! "
)

SUBSTRINGS = {
    "slop_phrase": _SLOP_PHRASES_LITERAL,
    "tone": _META_COMM_LITERALS + _FALSE_NARRATIVITY_LITERALS,
    "weasel": _WEASEL_LITERALS,
    "ai_disclosure": _AI_DISCLOSURE_LITERALS,
    "verbose_phrase": tuple(_VERBOSE_BY_PHRASE),
    "throat_clearing": _THROAT_CLEARING_PHRASES,
    "over_explanation": _OVER_EXPLANATION_PHRASES,
    "cliche_phrase": _CLICHE_PHRASES,
}
BOUNDED = {
    "slop_word": _ALL_SLOP_WORDS,
    "qualifier_word": _QUALIFIER_TERMS,
    "pretentious_word": tuple(_PRETENTIOUS_BY_WORD),
    "ecstatic_adjective": _ECSTATIC_TERMS,
    "redundant_pair": _REDUNDANT_PAIRS,
    "foreign_phrase": tuple(_FOREIGN_BY_PHRASE),
}
Rules: TypeAlias = dict[str, tuple[str, ...]]


def local(profile: str) -> Rules:
    """Project one packaged pipeline onto its finite spelling lists."""
    available = SUBSTRINGS | BOUNDED
    result = {}
    for rule in load_preset(profile).rules:
        if rule.name in available:
            result[rule.name] = available[rule.name]
        if rule.name == "substantial_prose_style":
            result[rule.name] = tuple(rule.config.phrases)
        if rule.name == "tone":
            result["openers"] = OPENERS
        if rule.name == "ai_disclosure":
            result["disclosures"] = DISCLOSURES
    return result


PROFILES = {p: local(p) for p in PRESET_CHOICES}
DEFAULT = PROFILES["default"]
BATCHES = {
    name: {k: DEFAULT[k] for k in keys}
    for name, keys in {
        "Words": ("slop_word",),
        "Phrases": ("slop_phrase",),
        "Signals": ("tone", "weasel", "ai_disclosure", "disclosures"),
        "Openers": ("openers",),
    }.items()
}


def base_face(chars: str) -> TTFont:
    """Instantiate the same face and mirror v1 metrics for all required glyphs."""
    base = TTFont(
        HERE / "../../benchmark/assets/fonts/Literata-Variable.ttf",
        recalcTimestamp=False,
    )
    font = instantiateVariableFont(base, {"wght": 400, "opsz": 12}, inplace=True)
    for table in ("STAT", "GSUB"):
        del font[table]

    font["name"].removeNames(nameID=25)
    cmap = font.getBestCmap()
    glyphs = [cmap[ord(c)] for c in chars]
    for glyph in glyphs:
        annotate(font, glyph)
    font.setGlyphOrder(font["glyf"].glyphOrder)
    # Mirror Literata's explicit pairs and class kerning on the new glyphs.
    pairs, groups = font["GPOS"].table.LookupList.Lookup[2].SubTable
    for pair_set in pairs.PairSet:
        for record in pair_set.PairValueRecord.copy():
            if record.SecondGlyph in glyphs:
                extra = copy(record)
                extra.SecondGlyph += ".flag"
                pair_set.PairValueRecord.append(extra)
        pair_set.PairValueRecord.sort(key=lambda r: font.getGlyphID(r.SecondGlyph))
    for g in glyphs:
        if g in pairs.Coverage.glyphs:
            pairs.PairSet.append(pairs.PairSet[pairs.Coverage.glyphs.index(g)])
            pairs.Coverage.glyphs.append(g + ".flag")
        if g in groups.Coverage.glyphs:
            groups.Coverage.glyphs.append(g + ".flag")
        for classes_by_name in (groups.ClassDef1.classDefs, groups.ClassDef2.classDefs):
            if g in classes_by_name:
                classes_by_name[g + ".flag"] = classes_by_name[g]
    return font


def substitutions(rules: Rules) -> list[str]:
    """Apply phrase priority, longest first per group, marking glyphs once."""
    lines = []

    def sequence(term: str) -> None:
        """Apply a single-glyph substitution to each position in a match."""
        seq = [f"@c{ord(c)}'" for c in term]
        match = " lookup Flag ".join(seq) + " lookup Flag"
        if term in OPENERS:
            lines.append(
                f"sub [period exclam question] space {match} [comma exclam space];"
            )
        else:
            if term in bounded:
                lines.append(f"ignore sub {' '.join(seq)} @word;")
            lines.append(f"sub {match};")

    free = {t for k in rules if k in SUBSTRINGS for t in rules[k]}
    bounded = {
        t for k in rules if k not in SUBSTRINGS and k != "openers" for t in rules[k]
    } - free
    for term in sorted(free, key=lambda t: (-len(t), t)):
        sequence(term)
    if "openers" in rules:
        for term in OPENERS:
            sequence(term)
    if bounded:
        lines.append("ignore sub @word @initial';")
    words = bounded.intersection(_ALL_SLOP_WORDS) if "slop_word" in rules else set()
    for term in sorted(bounded - words, key=lambda t: (-len(t), t)):
        sequence(term)
    if "slop_word" in rules:
        # Conservative subset of the adjacent name check. Require a complete
        # title token, a single space and a visible delimiter on the far side.
        for n in range(1, 12):
            title = "@upper" + " @lower" * n
            lines.append(f"ignore sub @stop {title} space @upper';")
            for size in sorted({len(w) for w in _ALL_SLOP_WORDS if "-" not in w}):
                lines.append(
                    f"ignore sub @upper' {'@lower ' * (size - 1)}space {title} @stop;"
                )
    for term in sorted(words, key=lambda t: (-len(t), t)):
        sequence(term)
    return lines


def build(out: Path, name: str, features: dict[str, Rules]) -> None:
    """Write one face, sharing lookups across equivalent stylistic sets."""
    family = "Sleuth " + name
    font = compile_face(family, features)
    font.save(out / (family.replace(" ", "") + ".ttf"))
    print(name, len(font["GSUB"].table.LookupList.Lookup) - 1, "distinct lookup(s)")


def compile_face(family: str, features: dict[str, Rules]) -> TTFont:
    """Compile a named Literata derivative without writing any kit files."""
    chars = "".join(
        sorted(
            set(
                "".join(
                    t for r in features.values() for terms in r.values() for t in terms
                )
            )
        )
    )
    both = "".join(sorted(set(chars + chars.upper())))
    font = base_face(both)
    ps = family.replace(" ", "") + "-Regular"
    for key, value in {
        1: family,
        3: "2.000;" + ps,
        4: family + " Regular",
        5: "Version 2.000",
        6: ps,
    }.items():
        font["name"].setName(value, key, 3, 1, 1033)
    font["head"].fontRevision = 2
    cmap = font.getBestCmap()

    def glyphs(s: str) -> str:
        """List mapped names in character order."""
        return " ".join(cmap[ord(c)] for c in s)

    word = sorted({g for cp, g in cmap.items() if chr(cp).isalnum() or cp == 95})
    word += [g + ".flag" for g in glyphs(both).split() if g in word]
    lines = [
        "languagesystem DFLT dflt; languagesystem latn dflt;",
        f"@word = [{' '.join(word)}];",
        f"@upper = [{glyphs(ascii_uppercase)}]; @lower = [{glyphs(ascii_lowercase)}];",
        "@stop = [space comma exclam question colon semicolon parenleft parenright];",
        f"@initial = [{glyphs(both)}];",
        f"lookup Flag {{ sub @initial by [{' '.join(g + '.flag' for g in glyphs(both).split())}]; }} Flag;",
    ]
    lines += [
        f"@c{ord(c)} = [{glyphs(''.join(sorted({c, c.upper()})))}];" for c in chars
    ]
    unique: list[Rules] = []
    for tag, rules in features.items():
        if rules not in unique:
            unique.append(rules)
            lookup = "Review" + str(len(unique))
            lines.extend(
                [
                    f"lookup {lookup} useExtension {{",
                    *substitutions(rules),
                    f"}} {lookup};",
                ]
            )
        lines.append(
            f"feature {tag} {{ lookup Review{unique.index(rules) + 1}; }} {tag};"
        )
    addOpenTypeFeaturesFromString(font, "\n".join(lines), tables=["GSUB"])
    return font


NAMES = {
    "default": "Expanded",
    "writing_quality": "Quality",
    "casual": "Audience",
    "professional-email": "Audience",
    "leadership-update": "Audience",
    "all": "All",
}
TAGS = {p: f"ss{i:02d}" for i, p in enumerate(NAMES, 1)}
assert PROFILES.keys() == NAMES.keys()


def generate(out: Path) -> None:
    """Write the individual faces once per distinct projection."""
    out.mkdir(parents=True, exist_ok=True)
    built: dict[str, Rules] = {}
    for profile, rules in PROFILES.items():
        name = NAMES[profile]
        if name in built:
            assert rules == built[name], profile
        else:
            build(out, name, {"calt": rules})
            built[name] = rules


def package(out: Path) -> None:
    """Bundle Font Book faces, local Marked styles and an offline CSS demo."""
    generate(out)
    build(out, "Select", {TAGS[p]: r for p, r in PROFILES.items()})
    copyfile(HERE / "OFL.txt", out / "OFL.txt")
    for file in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
        copyfile(HERE / "../.." / file, out / file)
    css = (HERE / "Sleuth Default.css").read_text()
    choices = []
    selectors = []
    for profile, tag in TAGS.items():
        label = profile.replace("_", " ").replace("-", " ").title()
        active = " checked" if profile == "default" else ""
        choices.append(
            f'<label><input type="radio" name="review" id="{tag}"{active}>{label}</label>'
        )
        selectors.append(f'body:has(#{tag}:checked) {{ --review: "{tag}" 1 }}')
        for name, feature in [(NAMES[profile], "calt"), ("Select", tag)]:
            style = css.replace("Sleuth Default", "Sleuth " + name).replace(
                "SleuthDefault.ttf", "Sleuth" + name + ".ttf"
            )
            style = style.replace('"calt" 1', f'"{feature}" 1').replace(
                '"calt" 0', "normal" if name == "Select" else '"calt" 0'
            )
            (out / f"Sleuth {name} - {label}.css").write_text(style)
    samples = []
    for title, file in [("Original", "before.md"), ("Revision", "after.md")]:
        blocks = (
            (HERE / "../../examples/collaboration" / file)
            .read_text()
            .strip()
            .split("\n\n")
        )
        paragraphs = "\n".join(f"<p>{escape(s)}</p>" for s in blocks[1:])
        samples.append(f"<article><h2>{title}</h2>\n{paragraphs}</article>")
    page = (HERE / "profiles.html").read_text()
    for key, parts in [
        ("samples", samples),
        ("choices", choices),
        ("features", selectors),
    ]:
        page = page.replace(f"<!--{key}-->", "\n".join(parts))
    (out / "demo.html").write_text(page)


if __name__ == "__main__":
    package(Path(sys.argv[1]))
