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
from matplotlib.ticker import PercentFormatter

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


def agreement(folder, full=False):
    counts = json.loads((folder / "font-comparison.json").read_text())["counts"]
    names = ["Default", "Quality", "All"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.9), sharey=True)
    fig.subplots_adjust(left=0.14, right=0.97, top=0.71, bottom=0.17, wspace=0.17)
    title = (
        "Coverage across all Python rules"
        if full
        else "How closely do the font and Python agree?"
    )
    fig.text(0.04, 0.90, title, fontsize=21, weight="bold")
    scope = (
        "All rules in the corresponding Python profile"
        if full
        else "Only patterns encoded in each setting"
    )
    fig.text(0.04, 0.81, "9,001 newspaper pages   ·   " + scope, fontsize=13)
    for ax, denominator, heading, gap, color in (
        (
            axes[0],
            "engine" if full else "compiled_reference",
            "Python findings marked by the font",
            "missed",
            "#99afbf",
        ),
        (axes[1], "marks", "Font marks matching Python findings", "extra", ORANGE),
    ):
        for y, name in enumerate(names):
            c = counts[name]
            matched = c["matched" if full else "compiled_matched"]
            total = c[denominator]
            pct = 100 * matched / total
            ax.barh(y, pct, height=0.29, color=TEAL)
            ax.barh(y, 100 - pct, left=pct, height=0.29, color=color)
            ax.text(0, y - 0.25, f"{matched:,} matched", fontsize=11, va="bottom")
            ax.text(
                49,
                y - 0.25,
                f"{total - matched:,} {gap}",
                fontsize=11,
                color=INK,
                va="bottom",
            )
            ax.text(
                100,
                y - 0.25,
                f"{pct:.2f}%",
                fontsize=12,
                ha="right",
                va="bottom",
                weight="bold",
            )
        ax.set_title(heading, loc="left", fontsize=14, weight="bold", pad=8)
        ax.set_xlim(0, 100)
        ax.set_ylim(2.45, -0.75)
        ax.set_yticks(range(3), labels=names, weight="bold")
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.xaxis.set_major_formatter(PercentFormatter(100))
        ax.tick_params(axis="both", length=0, pad=7)
    fig.text(
        0.04,
        0.035,
        "A match requires the same page and exact character range. Adjacent marked glyphs count as one span.",
        fontsize=11,
    )
    filename = "font-comparison" if full else "font-compiled-coverage"
    fig.savefig(folder / (filename + ".png"), dpi=190, facecolor="white")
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
        "Processing time per page",
        fontsize=20,
        weight="bold",
    )
    fig.text(
        0.055,
        0.865,
        "128 newspaper pages   ·   Four rounds   ·   Apple M4   ·   Matching rule families",
        fontsize=12,
    )
    p90s = {
        k: statistics.quantiles(v, n=10, method="inclusive")[8] for k, v in data.items()
    }
    xmax = max(p90s.values())
    for profile, y in zip(profiles, [0, 1.65, 3.3]):
        for offset, (name, color) in zip([-0.42, 0, 0.42], styles.items()):
            med = statistics.median(data[(profile, name)])
            p90 = p90s[(profile, name)]
            ax.barh(y + offset, med, height=0.31, color=color)
            ax.plot([med, p90], [y + offset, y + offset], linewidth=1.7, color=color)
            ax.scatter([p90], [y + offset], s=18, color=color, zorder=3)
            ax.text(
                p90 + xmax * 0.02, y + offset, f"{med:.2f} ms", va="center", fontsize=11
            )
    ax.set_yticks([0, 1.65, 3.3], labels=profiles)
    ax.set_ylim(4, -0.7)
    ax.set_xlim(0, xmax * 1.28)
    ax.set_xlabel(
        "Milliseconds per page     ·     Bar = median     ·     Dot = 90th percentile"
    )
    ax.tick_params(axis="both", length=0)
    ax.legend(
        handles=[
            plt.Rectangle(
                (0, 0),
                1,
                1,
                color=c,
                label={
                    "Engine matched rules": "Python engine",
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
        "Python checks context and scores the text. Shaping selects marked glyphs.\nExtraction locates the marked spans. The timings exclude screen rendering.",
        fontsize=10,
    )
    fig.savefig(folder / "font-parity-timing.png", dpi=190, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    agreement(folder)
    agreement(folder, full=True)
    parity_timing(folder)
