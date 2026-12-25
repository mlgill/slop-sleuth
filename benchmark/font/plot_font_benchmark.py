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


def agreement(folder):
    counts = json.loads((folder / "font-comparison.json").read_text())["counts"]
    names = ["Initial Default", "Default", "Quality", "All"]
    labels = ["Initial Default font", "Default", "Quality", "All"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.25), sharey=True)
    fig.subplots_adjust(left=0.22, right=0.97, top=0.73, bottom=0.19, wspace=0.19)
    fig.text(
        0.055,
        0.94,
        "How much of Slop Sleuth can a font reproduce?",
        fontsize=21,
        weight="bold",
    )
    fig.text(
        0.055,
        0.865,
        "9,001 newspaper pages  ·  Exact character spans  ·  Original benchmark corpus",
        fontsize=13,
    )
    for ax, denominator, title, gap_color, gap_label in (
        (axes[0], "engine", "Engine findings reproduced", PALE, "Missed"),
        (axes[1], "marks", "Font marks matching engine", ORANGE, "Extra"),
    ):
        for y, name in enumerate(names):
            c = counts[name]
            pct = 100 * c["matched"] / c[denominator]
            ax.barh(y, pct, color=TEAL, height=0.42)
            ax.barh(y, 100 - pct, left=pct, color=gap_color, height=0.42)
            ax.text(
                0,
                y - 0.32,
                f"{c['matched']:,} / {c[denominator]:,}  ({pct:.1f}%)",
                fontsize=12,
                va="bottom",
                color=INK,
                weight="medium",
            )
        ax.set_title(title, loc="left", fontsize=15, weight="bold", pad=12)
        ax.set_xlim(0, 100)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.xaxis.set_major_formatter(PercentFormatter(100))
        ax.set_ylim(3.7, -0.75)
        ax.tick_params(axis="both", length=0)
        ax.set_yticks(range(4), labels=labels)
        ax.legend(
            handles=[
                plt.Rectangle((0, 0), 1, 1, color=TEAL, label="Exact match"),
                plt.Rectangle((0, 0), 1, 1, color=gap_color, label=gap_label),
            ],
            loc="lower left",
            bbox_to_anchor=(-0.01, -0.23),
            frameon=False,
            ncol=2,
            fontsize=11,
        )
    fig.text(
        0.055,
        0.045,
        "Default: original 24 rules. Quality: 14 writing rules + stock phrases. All: combined rules, identical spans counted once. Agreement is not human-labeled accuracy.",
        fontsize=9.5,
    )
    fig.savefig(folder / "font-comparison.png", dpi=190, facecolor="white")
    fig.savefig(folder / "font-comparison.svg", facecolor="white")
    plt.close(fig)


def compiled(folder):
    counts = json.loads((folder / "font-comparison.json").read_text())["counts"]
    names = ["Initial Default", "Default", "Quality", "All"]
    labels = ["Initial Default font", "Default", "Quality", "All"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.25), sharey=True)
    fig.subplots_adjust(left=0.22, right=0.97, top=0.73, bottom=0.19, wspace=0.19)
    fig.text(0.055, 0.94, "Slop Sleuth font feature parity", fontsize=21, weight="bold")
    fig.text(
        0.055,
        0.865,
        "9,001 newspaper pages · Comparing only patterns compiled into each font",
        fontsize=13,
    )
    for ax, denominator, title, gap_color, gap_label in (
        (axes[0], "compiled_reference", "Engine matches reproduced", PALE, "Missed"),
        (axes[1], "marks", "Font marks matching engine", ORANGE, "Extra / other"),
    ):
        for y, name in enumerate(names):
            c = counts[name]
            pct = 100 * c["compiled_matched"] / c[denominator]
            ax.barh(y, pct, height=0.42, color=TEAL)
            ax.barh(y, 100 - pct, left=pct, height=0.42, color=gap_color)
            ax.text(
                0,
                y - 0.32,
                f"{c['compiled_matched']:,} / {c[denominator]:,}  ({pct:.2f}%)",
                fontsize=12,
                weight="medium",
                va="bottom",
            )
        ax.set_title(title, loc="left", fontsize=15, weight="bold", pad=12)
        ax.set_xlim(0, 100)
        ax.set_ylim(3.7, -0.75)
        ax.set_yticks(range(4), labels=labels)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.xaxis.set_major_formatter(PercentFormatter(100))
        ax.tick_params(axis="both", length=0)
        ax.legend(
            handles=[
                plt.Rectangle((0, 0), 1, 1, color=TEAL, label="Exact match"),
                plt.Rectangle((0, 0), 1, 1, color=gap_color, label=gap_label),
            ],
            loc="lower left",
            bbox_to_anchor=(-0.01, -0.23),
            frameon=False,
            ncol=2,
            fontsize=11,
        )
    fig.text(
        0.055,
        0.045,
        "Exact page and character offsets. Engine findings limited to finite spellings implemented in the selected font; document-wide and unsupported patterns excluded.",
        fontsize=9.5,
    )
    fig.savefig(folder / "font-compiled-coverage.png", dpi=190, facecolor="white")
    fig.savefig(folder / "font-compiled-coverage.svg", facecolor="white")
    plt.close(fig)


def timing(folder):
    data = {}
    with (folder / "font-timing.csv").open() as f:
        for row in csv.DictReader(f):
            data.setdefault(row["mode"], []).append(int(row["ns"]) / 1e6)
    names = [
        "Engine Default",
        "Engine Quality",
        "Engine Baseline",
        "Font Off",
        "Font Default",
        "Font Quality",
        "Font All",
        "Default + extraction",
        "Quality + extraction",
        "All + extraction",
    ]
    labels = [
        "Engine · Default",
        "Engine · Quality",
        "Engine · Baseline",
        "Font · Off",
        "Font · Default",
        "Font · Quality",
        "Font · All",
        "Default + extraction",
        "Quality + extraction",
        "All + extraction",
    ]
    ys = [0, 1, 2, 3.5, 4.5, 5.5, 6.5, 8, 9, 10]
    fig, ax = plt.subplots(figsize=(10.4, 7.7))
    fig.subplots_adjust(left=0.29, right=0.94, top=0.81, bottom=0.22)
    fig.text(
        0.055, 0.95, "How much time does the font take?", fontsize=22, weight="bold"
    )
    fig.text(
        0.055,
        0.895,
        "128 benchmark pages · Four paired rounds · Apple M4 · Warm per-page calls",
        fontsize=12,
    )
    medians = {name: statistics.median(data[name]) for name in names}
    p90s = {
        name: statistics.quantiles(data[name], n=10, method="inclusive")[8]
        for name in names
    }
    x = max(p90s.values())
    for y, name in zip(ys, names):
        m, p90 = medians[name], p90s[name]
        color = (
            "#496b80"
            if name.startswith("Engine")
            else (TEAL if name.startswith("Font") else "#a97a3e")
        )
        ax.barh(y, m, color=color, height=0.49)
        ax.plot([m, p90], [y, y], color=color, linewidth=2.1)
        ax.scatter([p90], [y], color=color, s=23, zorder=3)
        ax.text(x * 1.05, y, f"{m:.2f} / {p90:.2f}", va="center", fontsize=12)
    ax.text(x * 1.05, -0.75, "Median / p90", fontsize=11, weight="bold")
    ax.set_yticks(ys, labels=labels)
    ax.set_ylim(10.6, -1.1)
    ax.set_xlim(0, x * 1.53)
    ax.set_xticks([t for t in range(0, int(x) + 1, 5)])
    ax.set_xlabel(
        "Milliseconds per page (bar and label = median; dot = 90th percentile)"
    )
    ax.tick_params(axis="both", length=0)
    fig.text(
        0.055,
        0.055,
        "Font: buffer creation and HarfBuzz shaping, without page layout. Off shapes the same font with no review marks.\nExtraction adds Python glyph inspection and exact-span grouping. Engine includes parsing, rules, scoring and results.",
        fontsize=10.5,
    )
    fig.savefig(folder / "font-timing.png", dpi=190, facecolor="white")
    fig.savefig(folder / "font-timing.svg", facecolor="white")
    plt.close(fig)
    print("Median ms", medians)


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
        "Speed when comparing the same rule families",
        fontsize=20,
        weight="bold",
    )
    fig.text(
        0.055,
        0.865,
        "128 newspaper pages · Four paired rounds · Apple M4 · Warm calls",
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
        "Milliseconds per page (bar and label = median; dot = 90th percentile)"
    )
    ax.tick_params(axis="both", length=0)
    ax.legend(
        handles=[
            plt.Rectangle((0, 0), 1, 1, color=c, label=k) for k, c in styles.items()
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
        "Engine runs just the 5, 10 or 15 corresponding rule families and extracts matches to implemented spellings.\nIt still performs context checks and scoring; font shaping does not. Extraction groups the marked glyph offsets.",
        fontsize=10,
    )
    fig.savefig(folder / "font-parity-timing.png", dpi=190, facecolor="white")
    fig.savefig(folder / "font-parity-timing.svg", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    agreement(folder)
    if (
        "compiled_reference"
        in json.loads((folder / "font-comparison.json").read_text())["counts"]["All"]
    ):
        compiled(folder)
    if (folder / "font-timing.csv").exists():
        timing(folder)
    if (folder / "font-parity-timing.csv").exists():
        parity_timing(folder)
