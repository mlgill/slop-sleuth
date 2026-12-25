# Font-encoded raw penalty experiment

This local experiment extends the existing selectable font with four opt-in
GPOS features. It does not change visible highlighting, source text, the web
viewer, Marked integration or engine. Do not activate a scoring feature on
visible text: it intentionally changes glyph advances.

| Measurement profile | Feature |
|---|---|
| Baseline | ss04 |
| Casual | ss05 |
| Professional | ss06 |
| Leadership | ss07 |

Shape the same text twice (all mark features off); use one scoring feature in
the second shaping only. Sum the horizontal advance differences and divide by
64 font units. That is the raw number of penalty points, not the engine's
nonlinear, normalized 0–100 score. GPOS adjusts one glyph advance per pattern
occurrence, with independent rule-family lookups allowing stacked penalties
at the same location. The full engine's weights are read from its existing
scoring pipelines; none were retuned. Professional and Leadership have equal
finite-rule weights, with distinct full-engine configurations.

## Results

HarfBuzz and native Apple CoreText agree exactly on the four full example
documents and preserve inactive advance widths and the three independent
mark-feature widths. Scores in this table are ordered Baseline, Casual,
Professional, Leadership.

| Example | Font raw points | Engine finite raw | Full engine raw | Full engine score |
|---|---|---|---|---|
| Library workshop (before) | 9, 7, 10, 10 | 9, 7, 10, 10 | 9, 7, 10, 12 | 33, 42, 29, 23 |
| Library workshop (after) | 0, 0, 0, 0 | 0, 0, 0, 0 | 0, 0, 0, 0 | 100, 100, 100, 100 |
| Collaboration (before) | 42, 40, 42, 42 | 42, 40, 42, 42 | 53, 49, 52, 52 | 0, 0, 0, 0 |
| Collaboration (after) | 0, 0, 0, 0 | 0, 0, 0, 0 | 0, 0, 0, 0 | 100, 100, 100, 100 |

The native shaping test also verifies e.g. "in order to" costs 2/1/2/2
and "end result" costs 1/1/2/2. A self-disclosure term costs 10 in
each profile. The HarfBuzz boundary/case probes match the finite engine
for all four profiles.

On a reproducible random sample of 200 of the same 9,001 newspaper pages
(seed 20261225; SHA256 and row indices in the JSON), **182/200 pages
(91%) have exact finite raw score agreement for every profile**.

| Profile | Font raw total | Engine finite total | Entire engine total | Absolute page error |
|---|---:|---:|---:|---:|
| Baseline | 1260 | 1262 | 5682 | 42 |
| Casual | 1170 | 1172 | 5584 | 42 |
| Professional | 1264 | 1266 | 6175 | 42 |
| Leadership | 1264 | 1266 | 6153 | 42 |

Each profile has 20 excess and 22 missing points in the per-page sum;
the net difference of 2 hides those disagreements. For Baseline, the
sum of absolute differences is 3.33% of finite engine points.

Illustrative real newspaper disagreements: row 3448 has an engine hit
for "absolutely" (+2) and no font hit. The existing font opener
approximation requires punctuation followed by a single literal space,
not line/document starts or arbitrary whitespace, unlike the regex.
Row 2794 contains "At Perseverance Superintendent H." and "Alaska-Juneau
and Perseverance"; font flags both but engine records only one
"perseverance", consistent with different proper-noun suppression.
These are disagreements with the engine, not human-labeled false positives.

## Browser DOM limitation and a working alternative

WebKit's DOM layout measurement does **not** reproduce native shaping:
the library example before is 4/4/4/4 and collaboration before is
36/36/36/36, despite matching original off and mark-only widths.
Single-word patterns work, but probes such as "in order to" and "end
result" measure zero. The font itself is not at fault.

A follow-up experiment isolates the problem and verifies two browser
alternatives in actual macOS WKWebView (macOS 27.3.1, Apple M4).
Canvas `measureText()` with a separate @font-face alias per scoring feature
preserves multiword penalties; a HarfBuzz WASM module inside the same
WKWebView also does. All four profile widths match native HarfBuzz and
CoreText across the fourteen tested cases. See [WEBKIT-SHAPING.md](WEBKIT-SHAPING.md)
and `weighted-probe-results.json` for the minimum probes, timings,
reproduction and constraints. We recommend Canvas as the simplest next
browser experiment; no need to install fonts or ship a JS shaper just
to fix this particular issue. No live viewer changes were made.

## Scope and limitations

Finite engine raw means the sum of recorded engine violations whose rule
and matched text belong to the font's finite spelling inventory (17
lookup groups, 15 rule families, including bounded terms and the five
finite disclosure spellings). It is not the full engine raw score.
The font uses limited case and boundary matching, same-family
longest-first priority, single spaces and a conservative adjacent-name
approximation. It does not reproduce regexes with arbitrary whitespace,
line/document start openers, all punctuation and Unicode word semantics,
document thresholds, caps, Markdown/prose masking, structural metrics or
semantic analysis. Shape runs may split at whitespace, script, formatting,
fallback-font or layout boundaries. Same-family overlapping occurrences
are not guaranteed equivalent to Python regex iteration. DOM width measurement
loses cross-word scores on the tested WebKit version, while Canvas and
explicit shapers reproduce the font’s finite penalties. This does not
make them equivalent to the full engine score. No new ML model is involved.

## Repeat

From repo root:

```sh
uv run --offline experiments/font/weighted_score.py > experiments/font/weighted-results.json
uv run --offline experiments/font/weighted_benchmark.py /path/to/rows.json > experiments/font/weighted-benchmark-results.json
clang -fobjc-arc -framework Foundation -framework CoreText -framework CoreGraphics experiments/font/weighted_coretext.m -o /tmp/weighted-coretext
/tmp/weighted-coretext > experiments/font/weighted-coretext-results.json
uv run --offline experiments/font/weighted_web.py
clang -fobjc-arc -framework WebKit -framework AppKit experiments/font/weighted_webkit.m -o /tmp/weighted-webkit
/tmp/weighted-webkit "$PWD/experiments/font/weighted-webkit.html" > experiments/font/weighted-webkit-results.json
```

The generated font is ~455 KiB vs 321 KiB for the existing selectable
font. The standalone offline HTML is generated from the fonts by
weighted_web.py; no server or installation is needed.
