# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Experimental finite-rule raw penalties encoded in contextual GPOS advances."""

import json
from collections import Counter
from copy import deepcopy
from pathlib import Path

import uharfbuzz as hb
from build_select import ASSET, FEATURES
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from slop_sleuth import analyze_text
from slop_sleuth_reader.font.browser import PIPELINES
from slop_sleuth_reader.font.profiles import SUBSTRINGS

UNIT = 64
TAGS = dict(zip(PIPELINES, ("ss04", "ss05", "ss06", "ss07"), strict=True))
FAMILIES = FEATURES["ss03"]
ALIASES = {"openers": "tone", "disclosures": "ai_disclosure"}
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/slop_sleuth_reader/font/SlopSleuthWeighted.ttf"


def weight(profile, family):
    config = next(
        r.config
        for r in PIPELINES[profile].rules
        if r.name == ALIASES.get(family, family)
    )
    field = {"tone": "tone_penalty", "openers": "sentence_opener_penalty"}.get(
        family, "penalty"
    )
    return -getattr(config, field)


def position_rules(family, terms, points):
    """One advance per occurrence. Different rule families contribute independently."""
    for term in sorted(terms, key=lambda t: (-len(t), t)):
        seq = [f"@c{ord(c)}" for c in term]
        first = seq[0] + "'"
        match = " ".join([first, *seq[1:]])
        action = " ".join([first, f"<0 0 {points * UNIT} 0>", *seq[1:]])
        if family == "openers":
            yield f"pos [period exclam question] space {action} [comma exclam space];"
            continue
        if family not in SUBSTRINGS and family != "disclosures":
            yield f"ignore pos @word {match}, {match} @word;"
        if family == "slop_word":
            # Same conservative adjacent-name approximation as the mark font.
            for n in range(1, 12):
                name = "@upper" + " @lower" * n
                # Match only title-cased instances, not ordinary lowercase words.
                title = " ".join(
                    [f"@u{ord(term[0])}'", *[f"@l{ord(c)}" for c in term[1:]]]
                )
                if term.isalpha():
                    yield f"ignore pos @stop {name} space {title}, {title} space {name} @stop;"
        yield f"pos {action};"


def color_marks(font: TTFont) -> None:
    """Layer the original text color over red bars, with a heavier monochrome fallback."""
    layers = {}
    for flag in list(font.getGlyphOrder()):
        if not flag.endswith(".flag"):
            continue
        base = flag.removesuffix(".flag")
        bar = base + ".bar"
        width, bearing = font["hmtx"][flag]
        for name in (bar, flag):
            pen = TTGlyphPen(font.getGlyphSet())
            if name == flag:
                font.getGlyphSet()[base].draw(pen)
            pen.moveTo((20, -328))
            pen.lineTo((20, -218))
            pen.lineTo((width - 20, -218))
            pen.lineTo((width - 20, -328))
            pen.closePath()
            font["glyf"][name] = pen.glyph()
            font["hmtx"][name] = width, bearing if name == flag else 20
            font["vmtx"][name] = font["vmtx"][flag]
        layers[flag] = [(bar, 0), (base, 0xFFFF)]
    font.setGlyphOrder(font["glyf"].glyphOrder)
    font["COLR"] = buildCOLR(layers, version=0)
    font["CPAL"] = buildCPAL([[(0.85, 0.08, 0.09, 1.0)]])


def build(path):
    font = TTFont(ASSET, recalcTimestamp=False)
    original = deepcopy(font["GPOS"].table)
    cmap = font.getBestCmap()
    chars = sorted(set("".join(t for ts in FAMILIES.values() for t in ts)))
    word = sorted({g for cp, g in cmap.items() if chr(cp).isalnum() or cp == 95})

    def glyph(c: str) -> str:
        return cmap[ord(c)]

    lines = [
        "languagesystem DFLT dflt; languagesystem latn dflt;",
        f"@word = [{' '.join(word)}];",
        "@upper = [" + " ".join(glyph(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ") + "];",
        "@lower = [" + " ".join(glyph(c) for c in "abcdefghijklmnopqrstuvwxyz") + "];",
        "@stop = [space comma exclam question colon semicolon parenleft parenright];",
    ]
    for c in chars:
        lines.append(
            f"@c{ord(c)} = [{' '.join(sorted({glyph(c), glyph(c.upper())}))}];"
        )
        lines.append(f"@u{ord(c)} = [{glyph(c.upper())}];")
        lines.append(f"@l{ord(c)} = [{glyph(c)}];")
    # Compile each family/weight once, reuse identical lookups between profiles.
    lookups = {}
    for profile, tag in TAGS.items():
        use = []
        for family, terms in FAMILIES.items():
            points = weight(profile, family)
            if not points:
                continue
            key = (family, points)
            if key not in lookups:
                name = "Score" + str(len(lookups))
                lookups[key] = name
                lines += [
                    f"lookup {name} useExtension {{",
                    *position_rules(family, terms, points),
                    f"}} {name};",
                ]
            use.append(lookups[key])
        lines += [
            f"feature {tag} {{",
            *[f"lookup {name};" for name in use],
            f"}} {tag};",
        ]
    addOpenTypeFeaturesFromString(font, "\n".join(lines), tables=["GPOS"])
    score = font["GPOS"].table
    # Append scoring lookups without replacing any of Literata's original positioning.
    offset = len(original.LookupList.Lookup)

    def relocate(obj):
        if isinstance(obj, list):
            for item in obj:
                relocate(item)
        elif hasattr(obj, "__dict__"):
            if type(obj).__name__ == "PosLookupRecord":
                obj.LookupListIndex += offset
            for item in vars(obj).values():
                relocate(item)

    relocate(score.LookupList.Lookup)
    original.LookupList.Lookup.extend(score.LookupList.Lookup)
    original.LookupList.LookupCount = len(original.LookupList.Lookup)
    old_features = original.FeatureList.FeatureRecord
    assert all(
        old_features[-1].FeatureTag < r.FeatureTag
        for r in score.FeatureList.FeatureRecord
    )
    for record in score.FeatureList.FeatureRecord:
        record.Feature.LookupListIndex = [
            i + offset for i in record.Feature.LookupListIndex
        ]
    indices = list(
        range(
            len(old_features), len(old_features) + len(score.FeatureList.FeatureRecord)
        )
    )
    old_features.extend(score.FeatureList.FeatureRecord)
    original.FeatureList.FeatureCount = len(old_features)
    for record in original.ScriptList.ScriptRecord:
        if record.ScriptTag not in ("DFLT", "latn"):
            continue
        for lang in [
            record.Script.DefaultLangSys,
            *[r.LangSys for r in record.Script.LangSysRecord],
        ]:
            if lang is not None:
                lang.FeatureIndex.extend(indices)
                lang.FeatureCount = len(lang.FeatureIndex)
    font["GPOS"].table = original
    # Distinct experimental face, never installed.
    for key, val in {
        1: "Slop Sleuth - Weighted",
        3: "2.000;SlopSleuthWeighted-Regular",
        4: "Slop Sleuth - Weighted Regular",
        6: "SlopSleuthWeighted-Regular",
    }.items():
        font["name"].setName(val, key, 3, 1, 1033)
    color_marks(font)
    font.save(path)


def shape(face, text, tag=None):
    # HarfBuzz operates on separate runs, never a multi-line text block.
    widths, glyphs = [], []
    for line in filter(None, text.splitlines()):
        buf = hb.Buffer()
        buf.add_str(line)
        buf.direction, buf.script, buf.language = "ltr", "Latn", "en"
        hb.shape(face, buf, {k: k == tag for k in (*TAGS.values(), *FEATURES)})
        widths.extend(p.x_advance for p in buf.glyph_positions)
        glyphs.extend(g.codepoint for g in buf.glyph_infos)
    return glyphs, widths


def evaluate(text, faces):
    original, weighted = faces
    glyphs, off = shape(weighted, text)
    assert (glyphs, off) == shape(original, text), "off width / glyph mismatch"
    for mark in FEATURES:
        _, marked = shape(weighted, text, mark)
        assert marked == off, "visible mark altered width"
    rows = {}
    for profile, tag in TAGS.items():
        on_glyphs, on = shape(weighted, text, tag)
        assert glyphs == on_glyphs
        delta = sum(on) - sum(off)
        assert delta % UNIT == 0
        report = analyze_text(text, pipeline=PIPELINES[profile])
        included = [
            v
            for v in report["violations"]
            if v["rule"] in {ALIASES.get(k, k) for k in FAMILIES}
            and v["match"].casefold()
            in {
                t.casefold()
                for k, terms in FAMILIES.items()
                if ALIASES.get(k, k) == v["rule"]
                for t in terms
            }
        ]
        rows[profile] = {
            "font_raw": delta // UNIT,
            "engine_finite_raw": -sum(v["penalty"] for v in included),
            "engine_full_raw": -report["total_penalty"],
            "engine_score": report["score"],
            "word_count": report["word_count"],
            "finite_rules": dict(Counter(v["rule"] for v in included)),
        }
    return rows


if __name__ == "__main__":
    build(OUT)
    faces = [hb.Font(hb.Face(path.read_bytes())) for path in (ASSET, OUT)]
    cases = {
        f"{name}_{phase}": (ROOT / "examples" / name / f"{phase}.md").read_text()
        for name in ("library-workshop", "collaboration")
        for phase in ("before", "after")
    }
    cases.update(
        {
            "boundary": "preRobust robust2 _robust robust. A robust bridge. Foster John, John Foster, however he left. Certainly, here is a bridge. "
            + "We took the bus home. " * 8,
            "case_overlap": "IN ORDER TO work, in order to work. Would you like me to delve into this? As of my knowledge cutoff. "
            + "We took the bus home. " * 8,
        }
    )
    results = {name: evaluate(text, faces) for name, text in cases.items()}
    for name, profiles in results.items():
        assert all(
            r["font_raw"] == r["engine_finite_raw"] for r in profiles.values()
        ), name
    assert [r["font_raw"] for r in results["library-workshop_before"].values()] == [
        9,
        7,
        10,
        10,
    ]
    assert [r["font_raw"] for r in results["collaboration_before"].values()] == [
        42,
        40,
        42,
        42,
    ]
    print(
        json.dumps(
            {
                "unit": UNIT,
                "tags": TAGS,
                "weights": {p: {f: weight(p, f) for f in FAMILIES} for p in TAGS},
                "cases": results,
            },
            indent=2,
        )
    )
