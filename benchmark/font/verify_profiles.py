# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Exercise rendered glyphs, then optionally compare exact newspaper offsets."""

from functools import cache
from pathlib import Path
from typing import TypeAlias

import uharfbuzz as hb

Spans: TypeAlias = set[tuple[int, int]]


@cache
def face(path: Path) -> tuple[hb.Font, set[int]]:
    """Find marked glyph IDs in this face."""
    font = hb.Font(hb.Face(path.read_bytes()))
    return font, {
        i
        for i in range(font.face.glyph_count)
        if font.glyph_to_string(i).endswith(".flag")
    }


def shape(path: Path, text: str, tag: str, check: bool) -> Spans:
    """Use v1's English run and adjacent cluster definition."""
    font, flags = face(path)

    def render(enabled: bool) -> hb.Buffer:
        """Shape the same run with one feature selected or disabled."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.direction, buf.script, buf.language = "ltr", "Latn", "en"
        hb.shape(font, buf, {tag: enabled})
        return buf

    on = render(True)
    indices = {g.cluster for g in on.glyph_infos if g.codepoint in flags}
    if check:
        off = render(False)
        assert not any(g.codepoint in flags for g in off.glyph_infos)
        assert [p.x_advance for p in on.glyph_positions] == [
            p.x_advance for p in off.glyph_positions
        ], (path, tag, text[:100])
    return set(
        zip(
            sorted(i for i in indices if i - 1 not in indices),
            sorted(i + 1 for i in indices if i + 1 not in indices),
            strict=True,
        )
    )
