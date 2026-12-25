# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Build the marking face used for the newspaper comparison."""

from string import ascii_lowercase, ascii_uppercase

from build import HERE

from slop_sleuth_reader.font.profiles import _ALL_SLOP_WORDS, OPENERS, SUBSTRINGS, Rules
from slop_sleuth_reader.font.profiles import DEFAULT as DEFAULT
from slop_sleuth_reader.font.profiles import FEATURES as FEATURES
from slop_sleuth_reader.font.profiles import QUALITY as QUALITY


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


def compile_face(family: str, features: dict[str, Rules]):
    """Compile a named Literata derivative without writing any kit files."""
    from build import base_face
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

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


ASSET = HERE / "SlopSleuthSelect.ttf"

if __name__ == "__main__":
    compile_face("Slop Sleuth - Select", FEATURES).save(ASSET)
