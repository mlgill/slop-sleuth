"""Compiled rule inventories for each marking choice."""

from typing import TypeAlias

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
QUALITY = PROFILES["writing_quality"] | {
    "substantial_prose_style": PROFILES["professional-email"]["substantial_prose_style"]
}
FEATURES = {"ss01": DEFAULT, "ss02": QUALITY, "ss03": DEFAULT | QUALITY}
