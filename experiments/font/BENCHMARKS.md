# Font benchmarks

The preview loads `SlopSleuthWeighted.ttf`. It adds four positioning features (ss04–ss07) to the marking features (ss01–ss03) in `SlopSleuthSelect.ttf`. Only the offscreen Canvas uses scoring features. The weighted face draws a thicker red bar beneath each marked glyph using COLR and CPAL. A monochrome outline carries the same bar for renderers without color layers. Each point adds 64 font units, or four pixels at 62.5 px. The original two-rule `SleuthDefault.ttf` serves as a historical control.

All three derive from [Literata](../../benchmark/assets/fonts/Literata-Variable.ttf) at weight 400 and optical size 12. Copyright 2017 The Literata Project Authors, [SIL Open Font License 1.1](OFL.txt). See [credits](../../THIRD_PARTY_NOTICES.md) for Eric W. Tramel’s upstream work. The scripts pin fontTools and HarfBuzz bindings separately from the main package.

Run from the repository root. The fonts are included. To rebuild them, run these commands in order.

```sh
uv run experiments/font/build.py
uv run experiments/font/build_select.py
uv run experiments/font/weighted_score.py
```

We measured the [marking fonts](https://github.com/mlgill/slop-sleuth/tree/e049670eb5bea473d38c3081bbf69f9cd5637ca4/experiments/font) and [weighted penalties](https://github.com/mlgill/slop-sleuth/tree/1e46b6834efdbe5793df2f0e04fe66f63046b6b9/experiments/font) on December 25, 2026. The span and timing comparisons shaped each page in a single HarfBuzz buffer with `SlopSleuthSelect.ttf`. The separate 200-page check used the weighted font before the red underline was added.

[Recorded results](results/) include warm timings on Apple M4, macOS 27.3.1 and HarfBuzz 12.3.2. Each mode used eight warmups and four rounds of 128 pages. To redraw the figures run `uv run experiments/font/plot_font_benchmark.py experiments/font/results`.

To repeat the measurements, use the [pinned public-domain shard](../../benchmark/README.md#inputs-and-limits). The extractor checks its hash and the 9,001 rows. The weighted sample uses seed 20261225.

```sh
export PYTHONHASHSEED=0
work=$(mktemp -d)
curl -fsSL https://huggingface.co/datasets/PleIAs/US-PD-Newspapers/resolve/39dc0a2a0113609fdcc2f865a25a6d8bafd1f5e6/ak_albatross_ver01.parquet -o "$work/paper.parquet"
uv run --python 3.10.15 benchmark/extract.py "$work/paper.parquet" "$work/rows.json"
rows="$work/rows.json"
out="$work/results"
uv run experiments/font/benchmark_fonts.py "$rows" "$out"
uv run experiments/font/weighted_benchmark.py "$rows" > "$out/weighted-benchmark-results.json"
uv run experiments/font/benchmark_font_timing.py "$rows" "$out/font-timing.csv"
uv run experiments/font/benchmark_parity_timing.py "$rows" "$out/font-parity-timing.csv"
uv run experiments/font/plot_font_benchmark.py "$out"
uv run experiments/font/audit_misses.py "$out" "$rows" > "$out/all-misses.jsonl"
```

The comparison counts exact span matches against Slop Sleuth. Compiled coverage counts only spellings in the font. Full coverage includes every engine rule. The pages have no human labels. The audit prints nearby OCR text for missed spans.

Use the parity plot to compare matching rule families. The plotting command also generates `font-timing.png` from the full timing CSV. That comparison includes engine work the fonts skip.

The [original WebKit measurements](https://github.com/mlgill/slop-sleuth/blob/1e46b6834efdbe5793df2f0e04fe66f63046b6b9/experiments/font/weighted-probe-results.json) record the 14 texts and all four profiles. The [probe instructions](https://github.com/mlgill/slop-sleuth/blob/1e46b6834efdbe5793df2f0e04fe66f63046b6b9/experiments/font/WEBKIT-SHAPING.md#reproduce) apply to that experiment commit.
