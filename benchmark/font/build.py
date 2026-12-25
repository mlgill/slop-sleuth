# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Build a single static review face from the default rules and Literata."""

from copy import copy
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from slop_sleuth.rules.sentence.slop_phrase import _SLOP_PHRASES_LITERAL
from slop_sleuth.rules.word.slop_word import _ALL_SLOP_WORDS

HERE = Path(__file__).resolve().parent
FAMILY = "Sleuth Default"
TERMS = _ALL_SLOP_WORDS + _SLOP_PHRASES_LITERAL


def annotate(font: TTFont, name: str) -> None:
    """Copy a glyph's outline and metrics, adding a short bar below it."""
    alternate = name + ".flag"
    width, bearing = font["hmtx"][name]
    glyphs = font.getGlyphSet()
    pen = TTGlyphPen(glyphs)
    glyphs[name].draw(pen)
    left = min(bearing, 24) if name != "space" else 24
    pen.moveTo((24, -290))
    pen.lineTo((24, -230))
    pen.lineTo((width - 24, -230))
    pen.lineTo((width - 24, -290))
    pen.closePath()
    font["glyf"][alternate] = pen.glyph()
    font["hmtx"][alternate] = width, left
    font["vmtx"][alternate] = font["vmtx"][name]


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


def build() -> None:
    """Compile whole-term substitutions, longest first, for Latin runs."""
    letters = sorted(set("".join(TERMS)))
    chars = "".join(sorted(set(letters + [c.upper() for c in letters])))
    font = base_face(chars)
    names = font["name"]
    for key, value in {
        1: FAMILY,
        3: "1.000;SleuthDefault-Regular",
        4: FAMILY + " Regular",
        5: "Version 1.000",
        6: "SleuthDefault-Regular",
    }.items():
        names.setName(value, key, 3, 1, 1033)

    cmap = font.getBestCmap()
    glyphs = [cmap[ord(c)] for c in chars]
    word = sorted({g for cp, g in cmap.items() if chr(cp).isalnum() or cp == 95})
    classes = {
        c: "[" + " ".join(cmap[ord(k)] for k in sorted({c, c.upper()})) + "]"
        for c in letters
    }
    rules = [
        "languagesystem DFLT dflt; languagesystem latn dflt;",
        f"@word = [{' '.join(word)}];",
        f"lookup Flag {{ sub [{' '.join(glyphs)}] by [{' '.join(g + '.flag' for g in glyphs)}]; }} Flag;",
        "feature calt {",
        f"ignore sub @word [{' '.join(glyphs)}]';",
    ]
    for term in sorted(TERMS, key=len, reverse=True):
        seq = [classes[c] + "'" for c in term]
        rules.append(f"ignore sub {' '.join(seq)} @word;")
        rules.append(f"sub {' lookup Flag '.join(seq)} lookup Flag;")
    rules.append("} calt;")
    addOpenTypeFeaturesFromString(font, "\n".join(rules), tables=["GSUB"])
    font.save(HERE / "SleuthDefault.ttf")
    print(len(_ALL_SLOP_WORDS), "words,", len(_SLOP_PHRASES_LITERAL), "phrases")


if __name__ == "__main__":
    build()
