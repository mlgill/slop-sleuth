# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib==3.10.8"]
# ///
"""Draw the font agreement and warm timing comparisons from recorded results."""

import csv
import json
import statistics
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

INK = "#192f42"
TEAL = "#08786e"
PALE = "#e0e7e9"
ORANGE = "#ba4921"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 13,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
    }
)


def agreement(folder):
    """Compare distinct page and character spans for encoded spellings."""
    counts = json.loads((folder / "font-comparison.json").read_text())["counts"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.7))
    fig.subplots_adjust(left=0.10, right=0.98, top=0.63, bottom=0.22, wspace=0.40)
    fig.text(
        0.04, 0.89, "Font vs. Python: detection agreement", fontsize=20, weight="bold"
    )
    fig.text(
        0.04,
        0.79,
        "9,001 pages   ·   Matched + missed = 100% of Python findings for the same patterns. Extras use that same total.",
        fontsize=12,
    )
    for ax, name in zip(axes, ("Default", "Quality", "All"), strict=True):
        c = counts[name]
        matched = c["compiled_matched"]
        reference = c["compiled_reference"]
        cells = [
            (matched, "Matched", TEAL),
            (c["marks"] - matched, "Extra", ORANGE),
            (reference - matched, "Missed", "#476583"),
            (None, "", PALE),
        ]
        for i, (value, label, color) in enumerate(cells):
            x, y = i % 2, i // 2
            ax.add_patch(
                plt.Rectangle(
                    (x, y),
                    1,
                    1,
                    facecolor=color if value else PALE,
                    edgecolor="white",
                    lw=2,
                )
            )
            ink = "white" if value else INK
            ax.text(
                x + 0.5,
                y + (0.34 if value is not None else 0.5),
                f"{value:,}" if value is not None else "—",
                ha="center",
                va="center",
                color=ink,
                fontsize=17,
                weight="bold",
            )
            ax.text(
                x + 0.5,
                y + 0.72,
                f"{label} {value / reference:.2%}" if value is not None else "",
                ha="center",
                va="center",
                color=ink,
                fontsize=10,
            )
        ax.set(xlim=(0, 2), ylim=(2, 0))
        ax.set_title(
            f"{name} · {reference:,} Python findings",
            fontsize=13,
            weight="bold",
            pad=10,
        )
        ax.set_xticks([0.5, 1.5], ["Python yes", "Python no"])
        ax.set_yticks([0.5, 1.5], ["Font yes", "Font no"])
        ax.tick_params(
            length=0, labelsize=10, top=True, labeltop=True, labelbottom=False
        )
    fig.text(
        0.04,
        0.08,
        "Adjacent marked characters form one span. All can join marks that the other settings count separately.\n—   The number of spans found by neither method is undefined.",
        fontsize=11,
    )
    fig.savefig(folder / "detection-agreement.png", dpi=190, facecolor="white")
    plt.close(fig)


def parity_timing(folder):
    data = {}
    with (folder / "font-parity-timing.csv").open() as f:
        for row in csv.DictReader(f):
            data.setdefault((row["profile"], row["implementation"]), []).append(
                int(row["ns"]) / 1e6
            )
    styles = {
        "Engine matched rules": "#496b80",
        "Font shaping": TEAL,
        "Font + extraction": "#a97a3e",
    }
    profiles = ["Default", "Quality", "All"]
    fig, ax = plt.subplots(figsize=(10.5, 6))
    fig.subplots_adjust(left=0.23, right=0.95, top=0.76, bottom=0.22)
    fig.text(
        0.055,
        0.94,
        "Font vs. Python: processing time per page",
        fontsize=20,
        weight="bold",
    )
    fig.text(
        0.055,
        0.865,
        "128 newspaper pages   ·   Four rounds   ·   Apple M4   ·   Matching rule families",
        fontsize=12,
    )
    xmax = max(statistics.median(v) for v in data.values())
    for profile, y in zip(profiles, [0, 1.65, 3.3]):
        for offset, (name, color) in zip([-0.42, 0, 0.42], styles.items()):
            med = statistics.median(data[(profile, name)])
            ax.barh(y + offset, med, height=0.31, color=color)
            ax.text(
                med + xmax * 0.02, y + offset, f"{med:.2f} ms", va="center", fontsize=11
            )
    ax.set_yticks([0, 1.65, 3.3], labels=profiles)
    ax.set_ylim(4, -0.7)
    ax.set_xlim(0, xmax * 1.28)
    ax.set_xlabel("Median milliseconds per page")
    ax.tick_params(axis="both", length=0)
    ax.legend(
        handles=[
            plt.Rectangle(
                (0, 0),
                1,
                1,
                color=c,
                label={
                    "Engine matched rules": "Python rules + scoring",
                    "Font shaping": "Font shaping",
                    "Font + extraction": "Shaping + mark extraction",
                }[k],
            )
            for k, c in styles.items()
        ],
        loc="upper left",
        bbox_to_anchor=(0, 1.12),
        frameon=False,
        ncol=3,
        fontsize=11,
    )
    fig.text(
        0.055,
        0.055,
        "Python filters results to the font’s spellings. Shaping selects marked glyphs.\nExtraction locates the marked spans. The timings exclude screen rendering.",
        fontsize=10,
    )
    fig.savefig(folder / "processing-time.png", dpi=190, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    agreement(folder)
    parity_timing(folder)
