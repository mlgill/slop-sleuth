# Sleuth Select

Open `demo.html` in the generated kit. Switch profiles, edit the sentence or choose Off. The short bars come from the font. Copying keeps the text intact. Use the existing scoring viewer for a full review.

## Try Marked later

Install `SleuthSelect.ttf` in Font Book for your user. Import `Sleuth Select - Default.css` into Marked and select that style for the two Research collaboration files. If the app ignores the selected feature, install `SleuthExpanded.ttf` and try `Sleuth Expanded - Default.css`. Each CSS file names its required face. Restore your previous style afterward. Marked itself remains untested.

Use one feature at a time. Replacing the CSS declaration clears the previous choice. The demo uses radio buttons. Manually enabling multiple sets can combine their marks.

```css
.draft { font-family: "Sleuth Select", serif; font-feature-settings: "ss01" 1; }
.draft.email { font-feature-settings: "ss04" 1; }
.draft.off { font-feature-settings: normal; }
```

## What the font found

Each row uses all 9,001 unmodified pages of the [v1 newspaper comparison](README.md#newspaper-comparison). HarfBuzz 12.3.2 shaped one English run per page. Adjacent marked clusters count as one span. Page, start and end must equal a unique `analyze_text` span. These figures measure agreement with Sleuth on unlabeled OCR. They cannot establish editorial accuracy.

| Independent Default batch | Exact / reference | Extra | Missed |
|---|---:|---:|---:|
| 80 words with a partial name check | 5,237 / 5,237 | 488 | 0 |
| 98 phrases with source substring matching | 2,186 / 2,187 | 0 | 1 |
| Tone literals, weasel phrases and disclosures | 105 / 105 | 0 | 0 |
| Two openers after punctuation | 55 / 461 | 2 | 406 |

Three spans occur in two batches. Expanded Default matched 7,580 of 7,987 distinct spans from these rule families. Literal matches rose from 7,156 to 7,423 of 7,424. On page 1,512, two matches overlap in `shall in addition`. The earlier `shall i` consumes the first letter of `in addition`. Neither face caught the latter span.

| Default comparison | Marks | Marks in reference | Extra | Missed | Coverage |
|---|---:|---:|---:|---:|---:|
| v1 vs original literals | 8,232 | 86.9% | 1,076 | 268 | 96.4% |
| Expanded vs original literals | 8,070 | 92.0% | 647 | 1 | 99.99% |
| v1 vs all findings | 8,232 | 86.9% | 1,076 | 32,790 | 17.9% |
| Expanded vs all findings | 8,070 | 93.9% | 490 | 32,366 | 19.0% |

The 647 extras include 157 matches outside the old literal list. The name check removed 588 extra word marks. It recognizes a neighboring title-case token of 2–12 letters with a single space and certain visible delimiters. It skips `(Foster Smith)` but can still mark `Foster` when the name ends the run.

## Six presets, four distinct faces

Local totals include the implemented rule families, including all opener positions, and exclude document metrics. Full totals include every unique span for that preset. The last column gives original and revised mark counts for Michelle Gill’s Research collaboration sample.

| Preset | Set | Fallback | Spellings | Matched / local | Extra | Full total | Collaboration |
|---|---|---|---:|---:|---:|---:|---:|
| default | ss01 | Expanded | 204 | 7,580 / 7,987 | 490 | 39,946 | 19 / 0 |
| writing_quality | ss02 | Quality | 125 | 32,953 / 32,995 | 0 | 66,637 | 1 / 0 |
| casual | ss03 | Audience | 75 | 5,109 / 5,117 | 0 | 24,411 | 2 / 0 |
| professional-email | ss04 | Audience | 75 | 5,109 / 5,117 | 0 | 24,411 | 2 / 0 |
| leadership-update | ss05 | Audience | 75 | 5,109 / 5,117 | 0 | 20,154 | 2 / 0 |
| all | ss06 | All | 329 | 40,532 / 40,982 | 490 | 101,587 | 19 / 0 |

The [packaged presets](../../src/slop_sleuth/rules/assets) give the three audiences identical verbosity, redundancy, cliché and stock phrase lists. Their penalties, reuse settings or semantic instructions differ. All combines Default and Writing Quality. For example, it marks `paradigm shift` once where Default marks `paradigm`.

Literal substitutions follow source substring or word-boundary rules within a run. The two finite disclosure patterns add five spellings. The opener subset requires a period, exclamation point or question mark, one space, then “certainly” or “absolutely” followed by a comma, exclamation point or space. It misses line starts. Curly apostrophes, nonbreaking hyphens, font fallback and wrapping can change matches.

The font cannot reliably see code regions, arbitrary placeholder contents, variable-length contrasts, grammar or sentence boundaries. Counts, caps, repetition, rhythm and scoring require broader context. Audience judgments still need semantic review.

## Reproduce from the repository root

```sh
out=$(mktemp -d)
uv run experiments/font/profiles.py "$out"
uv run experiments/font/verify_profiles.py "$out"
# Full comparison with the existing extraction. Append a preset name for one run.
uv run experiments/font/verify_profiles.py "$out" ../evidence/rows.json
```

HarfBuzz checked spellings, boundaries and advances. CoreText and HarfBuzz agreed on marked offsets for both samples, the inventory and probes with each feature and its separate face. Off produced no marks. In isolated WebKit at 1,250 px the six sample renders each matched their fallback pixel for pixel. The newspaper runs used the separate faces.

Renamed Literata 3.103 derivatives, weight 400 and optical size 12. Copyright 2017 The Literata Project Authors (https://github.com/googlefonts/literata). [SIL OFL 1.1](OFL.txt) applies to the fonts. See [MIT license](../../LICENSE) and [source credits](../../THIRD_PARTY_NOTICES.md) for Eric W. Tramel’s code and Michelle Gill’s sample.
