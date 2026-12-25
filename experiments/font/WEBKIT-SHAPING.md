# Why WebKit missed multiword penalties, and how to avoid it

The same scoring TTF and the same OpenType profile can yield different
advance widths depending on how a browser measures the text. We tested
macOS WKWebView (macOS 27.3.1, Apple M4); this is an observed browser
engine behavior, not a claim about internal WebKit code or every Safari
release. The evidence points to word-level DOM layout segmenting the
contextual positioning runs. Canvas measures the full line, retaining
context across spaces.

## Minimum reproducer

With the exact same font bytes and @font-face feature aliases, a DOM
span's getBoundingClientRect() drops penalties crossing spaces, while
Canvas measureText() gives the expected widths. Native shaping and
WebAssembly shaping agree with Canvas.

| Text | DOM, all profiles | Canvas / HarfBuzz / CoreText / WASM (B/C/P/L) |
|---|---:|---|
| robust | 2 | 2 / 2 / 2 / 2 |
| a robust bridge | 2 | 2 / 2 / 2 / 2 |
| robustness | 0 | 0 / 0 / 0 / 0 |
| in order to | 0 | 2 / 1 / 2 / 2 |
| end result | 0 | 1 / 1 / 2 / 2 |
| as of my knowledge cutoff. | 0 | 10 / 10 / 10 / 10 |
| in order to in order to | 0 | 4 / 2 / 4 / 4 |
| It worked. Certainly, we continued. | 0 | 2 / 2 / 2 / 2 |

"In order to" is the shortest complete multiword demonstration here.
The first three controls show that the DOM is loading the right font and
enabling the feature; it does not simply ignore scoring features. The
failure remains when the DOM uses the very same @font-face alias as Canvas.

The [Slop Sans design](https://github.com/context-dot-dev/slopsans/blob/5773ac559bea48bc2d12abc88c2ef1474c092f9d/DESIGN.md)
describes a hidden copy, and its [editor implementation](https://github.com/context-dot-dev/slopsans/blob/5773ac559bea48bc2d12abc88c2ef1474c092f9d/dist/index.html)
uses a large hidden span, disabled kerning, padding and preprocessing.
We also tried the large (2048 px), fixed, hidden-span style, padding and
disabled kerning. The minimal ASCII phrase probes still yield zero.
This tests their measurement strategy on *our* font and unchanged
fixtures, not their overall classifier or its font; their design reports
Chrome on macOS as the tested browser. We did not reproduce their
selected 160-word preprocessing or run their third-party classifier.

## One font, four aliases

The browser can load one TTF resource under four independent font
families, setting a feature descriptor on each alias. This is a minimal
illustration for Casual; the demo uses four aliases and explicitly
disables all other mark and score features. The same TTF is used
for the off and on measurements.

```css
@font-face {
  font-family: SleuthOff;
  src: url(SlopSleuthWeighted.ttf);
  font-feature-settings: "ss04" 0, "ss05" 0, "ss06" 0, "ss07" 0;
}
@font-face {
  font-family: SleuthCasual;
  src: url(SlopSleuthWeighted.ttf);
  font-feature-settings: "ss04" 0, "ss05" 1, "ss06" 0, "ss07" 0;
}
```

Once both fonts load, measure the exact same line in a Canvas context
twice. At 62.5 px (1000 UPEM / 16), one penalty point is 4 px; sum
width deltas across lines and divide by 4. No visible text is
drawn; the three marking features remain independent. This does not
change the input or require a model or separate rule engine in the
measurement. A scoring-enabled face is never used on visible text.

## Parity and timing

All 56 profile/case combinations (four complete example documents, ten
controlled probes) have exact raw penalty agreement for native
HarfBuzz, native CoreText, WebKit Canvas, and HarfBuzz WASM running
inside WebKit. Off-width matches the original unweighted face and the
three marking aliases preserve width in Canvas. The prior DOM
measurement is wrong on multiword patterns on this system.

| Engine / measurement | Workshop before, 324 words | Workshop after, 313 words | Collaboration before, 347 words | Collaboration after, 328 words |
|---|---:|---:|---:|---:|
| Native HarfBuzz (12.3.2) | 2.76 ms | 2.46 ms | 3.76 ms | 3.52 ms |
| Native Apple CoreText | 5.33 ms | 5.14 ms | 7.85 ms | 7.29 ms |
| WebKit Canvas | 5.38 ms | 4.94 ms | 7.85 ms | 7.28 ms |
| WebKit HarfBuzz WASM (15.0.0) | 4.13 ms | 3.91 ms | 6.05 ms | 5.63 ms |
| WebKit DOM (incorrect) | 0.23 ms | 0.21 ms | 0.19 ms | 0.20 ms |

These are warm-repeat mean time for a score request (off and one
profile), 20 repetitions of each of four profiles per example, fonts
already loaded and reusable. Browser rounding, caches, WASM memory
management and host scheduling affect the times. Do not treat this
as a cold-loading or cross-platform performance claim. On this run,
Canvas font loading took 3 ms; the optional WASM library and its font
initialized in 9 ms over a local loopback server. The WASM binary is
444,394 bytes plus its JS glue. The benchmark is not a speed comparison
against the full text analysis engine, which performs additional work.

The second, independent browser path is useful as a consistency
reference: HarfBuzzJS 1.6.4 shapes the entire line directly inside
WebKit, bypassing browser layout completely, and needs no server-side
text processing. The optional dependency is downloaded into a temporary
directory only for this experiment; no third-party artifacts were
committed. Canvas is simpler and dependency-free, so there is no
immediate reason to ship the WASM library. Direct HarfBuzz and CoreText
remain suitable native measurements. Other browsers, operating systems,
iOS, mixed-script and long production documents have not been verified
by this test.

## Reproduce

From repo root (macOS):

```sh
uv run --offline experiments/font/weighted_probe.py
uv run --offline experiments/font/weighted_probe.py --wasm > experiments/font/weighted-probe-results.json
```

The default test needs no npm package. The optional WASM test uses
pinned [harfbuzzjs 1.6.4](https://www.npmjs.com/package/harfbuzzjs/v/1.6.4)
from npm. The script copies the fonts and fixture data to a temporary
directory, starts an ephemeral loopback server, builds a private
WKWebView harness and native CoreText harness, verifies exact equality
against native uharfbuzz, then cleans up. No browser tab, font installation
or running viewer changes are needed. The generated JSON includes all
fixtures, exact widths, point totals, version and timing data.

## Suggested blog explanation

One tricky discovery was that shaping a font and measuring laid-out
browser text are not necessarily the same operation. In our WebKit
test, a hidden span returned zero penalty for “in order to” even though
it correctly counted individual words. The same font, same feature
and same text measured through Canvas produced the expected points, as
did native CoreText and HarfBuzz. We infer that the layout path separates
the words into shaping contexts; the Canvas path retains the phrase
context. WASM HarfBuzz is another way to obtain a direct shape
independently of browser layout. That fixes a measurement issue, not
the more general limits of the font: its finite patterns are still a
subset of the engine, and phrase context across separate lines, rich
document-level rules and semantic review are not represented in the
font penalty totals.
