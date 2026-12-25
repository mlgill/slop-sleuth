"""Group findings for the rendered preview."""

from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from html import escape

LABELS = {
    "slop_word": "Vague word",
    "slop_phrase": "Stock phrase",
    "cliche_phrase": "Cliché",
    "rhythm": "Sentence rhythm",
    "paragraph_cv": "Paragraph length variation",
    "paragraph_balance": "Paragraph balance",
    "tone": "Tone",
    "contrast_pair": "Contrast",
    "setup_resolution": "Setup and resolution",
    "qualifier_word": "Qualifier",
    "exclamation_density": "Exclamation marks",
}


# Aggregate checks from the pinned reader.js. A missing span alone proves no scope.
WIDE = {
    "bullet_density",
    "blockquote_density",
    "horizontal_rules",
    "paragraph_balance",
    "paragraph_cv",
    "rhythm",
    "exclamation_density",
    "colon_density",
    "em_dash",
    "copula_chain",
    "phrase_reuse",
}


def sections(text, report):
    from slop_sleuth_reader.presentation import blocks

    counts = Counter()
    local = []
    for block in blocks(text, report):
        kind = block["kind"]
        counts[kind] += 1  # Count even the clean blocks we won't display.
        local.append((f"{kind} {counts[kind]}", block, []))
    wide, outside, unknown = [], [], []
    cursor = 0
    items = enumerate(report["findings"], 1)
    for i, f in sorted(
        items, key=lambda pair: (pair[1]["start"] is None, pair[1]["start"])
    ):
        start = f["start"]
        if start is None:
            (wide if f["rule"] in WIDE else unknown).append(i)
            continue
        while cursor < len(local) and local[cursor][1]["end"] <= start:
            cursor += 1
        if cursor < len(local) and local[cursor][1]["start"] <= start:
            local[cursor][2].append(i)
        else:
            outside.append(i)
    return [
        ("Document-wide", None, wide),
        *local,
        ("Other passages", None, outside),
        ("No exact location", None, unknown),
    ]


def summary(title, block):
    label = f"<strong>{escape(title)}</strong>"
    if block is None:
        return label
    words, density = block["word_count"], block["density"]
    # Match the viewer's toFixed(1), including exact half-tenths.
    rate = (
        "Fewer than 20 words"
        if density is None
        else "Per 100 words: "
        + str(Decimal(density).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    )
    return (
        label + f" · {words} {'word' if words == 1 else 'words'}"
        f" · Penalty points: {block['penalty']} · {rate}"
    )
