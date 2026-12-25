# Font benchmarks

The preview loads `SlopSleuthWeighted.ttf`. It adds four positioning features (ss04–ss07) to the marking features (ss01–ss03) in `SlopSleuthSelect.ttf`. Only the offscreen Canvas uses scoring features. The weighted face draws a thicker red bar beneath each marked glyph using COLR and CPAL. A monochrome outline carries the same bar for renderers without color layers. Each point adds 64 font units, or four pixels at 62.5 px. The original two-rule `SleuthDefault.ttf` serves as a historical control.

All three derive from [Literata](../../benchmark/assets/fonts/Literata-Variable.ttf) at weight 400 and optical size 12. Copyright 2017 The Literata Project Authors, [SIL Open Font License 1.1](../../src/slop_sleuth_reader/font/OFL.txt). See [credits](../../THIRD_PARTY_NOTICES.md) for Eric Tramel’s upstream work. The scripts pin fontTools and HarfBuzz bindings separately from the main package.

Run from the repository root. The fonts are included. To rebuild them, run these commands in order.

```sh
uv run benchmark/font/build.py
uv run benchmark/font/build_select.py
uv run benchmark/font/weighted_score.py
```

The marking comparison shapes each page as a single HarfBuzz run with `SlopSleuthSelect.ttf`. The weighted check measures individual lines. The previews use `SlopSleuthWeighted.ttf`. The profile definitions come from [the reader](../../src/slop_sleuth_reader/font/profiles.py).

[Recorded results](results/) include warm timings on Apple M4, macOS 27.3.1 and HarfBuzz 12.3.2. Each of four rounds used eight warmup pages per mode followed by the same 128 timed pages. The order of modes reversed each round. The chart shows the median of 512 measurements per bar. To redraw the figures run `uv run benchmark/font/plot_font_benchmark.py benchmark/font/results`.

To repeat the measurements, use the [pinned public-domain shard](../../benchmark/python/README.md#inputs-and-limits). The extractor checks its hash and the 9,001 rows. The weighted sample uses seed 20261225.

```sh
export PYTHONHASHSEED=0
work=$(mktemp -d)
curl -fsSL https://huggingface.co/datasets/PleIAs/US-PD-Newspapers/resolve/39dc0a2a0113609fdcc2f865a25a6d8bafd1f5e6/ak_albatross_ver01.parquet -o "$work/paper.parquet"
uv run --python 3.10.15 benchmark/extract.py "$work/paper.parquet" "$work/rows.json"
rows="$work/rows.json"
out="$work/results"
uv run benchmark/font/benchmark_fonts.py "$rows" "$out"
uv run benchmark/font/weighted_benchmark.py "$rows" > "$out/weighted-benchmark-results.json"
uv run benchmark/font/benchmark_font_timing.py "$rows" "$out/font-timing.csv"
uv run benchmark/font/benchmark_parity_timing.py "$rows" "$out/font-parity-timing.csv"
uv run benchmark/font/plot_font_benchmark.py "$out"
uv run benchmark/font/audit_misses.py "$out" "$rows" > "$out/all-misses.jsonl"
```

The comparison uses only spellings encoded in each setting. A boundary mismatch can count as both a missed Python span and an extra font span. The [matrices](results/detection-agreement.png) count each character range once per page. Adjacent marked glyphs form one span, so the All counts need not add up to Default plus Quality. The [timing bars](results/processing-time.png) summarize the [individual measurements](results/font-parity-timing.csv). The audit prints nearby OCR text for missed spans.


For All, the middle half of the recorded times (inclusive quartiles with linear interpolation) ranged from 9.78 to 15.11 ms per page for Python, 8.97 to 13.42 ms for shaping and 9.82 to 15.00 ms for shaping with extraction. These ranges include page-length differences and repeated measurements. The small difference between the medians alone cannot establish a speed advantage.
