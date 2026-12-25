# Font benchmarks

Run these commands from the repository root. Follow the [newspaper extraction steps](README.md#reproduce-from-the-repository-root) to create `$work/rows.json` from the pinned PleIAs shard. The extractor checks the file hash and the count of 9,001 pages. Use the two fonts in this checkout.

```sh
export PYTHONHASHSEED=0
rows="$work/rows.json"
out="$work/results"
uv run experiments/font/benchmark_fonts.py "$rows" "$out"
uv run experiments/font/benchmark_font_timing.py "$rows" "$out/font-timing.csv"
uv run experiments/font/benchmark_parity_timing.py "$rows" "$out/font-parity-timing.csv"
uv run experiments/font/plot_font_benchmark.py "$out"
uv run experiments/font/audit_misses.py "$out" "$rows" > "$out/all-misses.jsonl"
```

The comparison counts exact span matches against Slop Sleuth. Compiled coverage counts only spellings in the font. Full coverage includes every engine rule. The pages have no human labels. The audit prints nearby OCR text for missed spans.

Use the parity plot to compare matching rule families. The full timing plot includes engine work that the fonts skip.
