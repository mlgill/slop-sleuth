# Sleuth Default

Open [demo.html](demo.html) beside [SleuthDefault.ttf](SleuthDefault.ttf). Toggle “Show font marks” or edit the last line. Plain text copies without the bars. The demo and font work offline without scripts or a processor.

Default has 19 word hits in the original [Research collaboration](../../examples/collaboration/before.md) and a shared benchmark with Eric W. Tramel’s slop-guard. The build reads [80 words](../../src/slop_sleuth/rules/word/slop_word.py) and [98 literal phrases](../../src/slop_sleuth/rules/sentence/slop_phrase.py) directly from the two Sleuth rules. It skips 22 of 24 default rules and the phrase rule’s regex template.

## Try Marked later

Install the TTF for your user in Font Book. Close unrelated previews because `--style` affects open windows. From the repository root, import the style and open the samples. Once both previews load, run the last command.

```sh
mk --add-style "$PWD/experiments/font/Sleuth Default.css"
mk "$PWD/examples/collaboration/before.md"
mk "$PWD/examples/collaboration/after.md"
mk --style "Sleuth Default"
```

Only `mk --help` was checked. Marked import and rendering remain unverified. Switch back to your previous style after the trial.

## What rendered

On macOS 27.3.1, CoreText loaded the file directly. It and HarfBuzz 12.3.2 marked all 19 literal spans in the original and zero in the [revision](../../examples/collaboration/after.md). Default returned 24 and zero findings overall. Both shapers marked the phrase and both complete words in the demo’s editable line. They left `Robustness` alone. HarfBuzz preserved horizontal advances across all 178 entries with `calt` on and off.

The local WebKit preview showed the bars under `cutting-edge` at 1,250 px. They disappeared when the hyphen split the word at 1,180 px. Markdown, rich HTML, font fallback and line wrapping can split or change runs. OpenType GSUB matches ASCII case variants, literal spaces and punctuation, with boundaries against mapped letters, numbers and `_`. It cannot evaluate arbitrary regex, code masking, wider context, document metrics or scores.

## Newspaper comparison

We used [the same newspaper pages as the Tramel comparison](../../benchmark/README.md#inputs-and-limits) on Sleuth `5e784a8`. Pierre-Carl Langlais compiled PleIAs/US-PD-Newspapers from Chronicling America scans (CC0-1.0). We used all 9,001 unmodified rows of the pinned `ak_albatross_ver01.parquet` shard. Each row went through `analyze_text` and HarfBuzz as a single English run. Adjacent `.flag` glyph clusters form one span. Matches require identical page, start and end offsets.

| Reference | Unique spans | Matched | Extra font marks | Missed |
| --- | ---: | ---: | ---: | ---: |
| Default words and literal phrases | 7,424 | 7,156 | 1,076 | 268 |
| All default findings | 39,946 | 7,156 | 1,076 | 32,790 |

The font matched 5,237 of 5,237 word spans and 1,919 of 2,187 phrase spans. Of 8,232 marks, 86.9% matched. Coverage was 96.4% for literals and 17.9% overall. Some findings share offsets, including whole-page spans. Counting duplicates, 7,160 of 45,399 findings matched.

These are disagreements with Sleuth on unlabeled OCR. For example, in a separate probe the font flagged `Foster` in `Foster Smith` where Sleuth skipped the name. Sleuth also matched `shall i` inside `shall issue`. The font required a whole word.

## Reproduce from the repository root

```sh
uv run experiments/font/build.py
uv run experiments/font/check.py
# Optional full run. The existing extractor verifies the SHA-256 and row count.
work=$(mktemp -d)
curl -q -fsSL https://huggingface.co/datasets/PleIAs/US-PD-Newspapers/resolve/39dc0a2a0113609fdcc2f865a25a6d8bafd1f5e6/ak_albatross_ver01.parquet -o "$work/paper.parquet"
uv run --python 3.10.15 benchmark/extract.py "$work/paper.parquet" "$work/rows.json"
uv run experiments/font/check.py "$work/rows.json"
```

Sleuth Default is a renamed [Literata](../../benchmark/assets/fonts/Literata-Variable.ttf) 3.103 derivative (400, optical size 12) under [SIL OFL 1.1](OFL.txt). It replaces the original substitution features, copies outlines and kerning, and adds bars to alternate glyphs. Copyright 2017 The Literata Project Authors (https://github.com/googlefonts/literata). See [MIT license](../../LICENSE) and [credits](../../THIRD_PARTY_NOTICES.md) for Eric W. Tramel’s code and Michelle Gill’s sample.
