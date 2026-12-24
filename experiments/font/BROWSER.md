# Slop Sleuth browser experiment

From the root of this checkout with its existing uv environment, run

```sh
uv run --offline --no-sync python -m experiments.font.browser
```

Open <http://127.0.0.1:48739/>. Start with the library workshop or choose Research collaboration under **Sample**. Edit either body. The shared title stays fixed. Switching samples preserves edits until you reload the page. Reset restores one draft. The server keeps edits in memory during analysis and writes no drafts. Stop it with Control-C.

## What the controls change

**Font marks** switches one OpenType feature at a time in the bundled Slop Sleuth - Select face. Default projects the finite spellings from the 24 original AI rules. Quality draws from the 14 writing rules and the stock phrases in the substantial prose rule. All combines both lists. The compiler merges duplicate spellings. For example, All marks `paradigm shift` once. A font can miss phrases across runs or mark text inside code.

**Full-document scoring** runs the Python analyzer on the title and body. Open the findings under either score to see individual penalties and pending guidance. A higher score and fewer penalty points mean fewer or lighter findings. Compare drafts with the same scoring choice. The raw rate divides the magnitude of the total penalty by the word count and multiplies by 100. The engine weights some repeated findings more heavily when it computes the score. Scoring starts at 10 words and rates appear at 20.

## How the experiment uses the packaged rules

Pass the result of `experiments.font.browser.scoring_pipeline("Baseline")` to `analyze_text` as the pipeline. Baseline keeps the packaged `all` rules and adds one writing quality detector. Each recorded stock phrase costs two points, the same as a cliché. At 50 prose words the rule returns shared review guidance. A person still needs to assess it. Guidance carries no penalty.

Casual, Professional and Leadership replace six configurations by rule class. They cover setup and resolution, phrase reuse, verbosity, redundant pairs, clichés and stock phrases. Casual charges one point each. Professional and Leadership charge two. Leadership checks for two occurrences of a six to eight word sequence. The other settings check for three occurrences of a four to eight word sequence. Audience scoring masks Markdown and HTML code across the pipeline and includes the chosen audience’s guidance. Baseline keeps each original detector’s code handling. The new detector always masks code.

The public presets keep their original inventories and settings. The browser uses the checked-in font. To rebuild just that asset with the font tools available, run `uv run experiments/font/build_select.py`. The [OFL](OFL.txt) covers the Literata derivative. See [credits](../../THIRD_PARTY_NOTICES.md) for the rules and example.

Both [worked examples](../../examples/README.md) are available as standalone Markdown originals and revisions.
