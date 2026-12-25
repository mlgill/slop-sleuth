# Slop Sleuth

![A tiny detective inspecting a paragraph](docs/assets/sleuth.svg)

[![CI](https://github.com/mlgill/slop-sleuth/actions/workflows/ci.yml/badge.svg)](https://github.com/mlgill/slop-sleuth/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CLI and MCP](https://img.shields.io/badge/interfaces-CLI%20%7C%20MCP%20%7C%20Hook-0A66C2)](#mcp-tools-and-audience-profiles)
[![Hosts](https://img.shields.io/badge/hosts-Claude%20Code%20%7C%20Codex-6E56CF)](#add-to-your-agent)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](./LICENSE)

Slop Sleuth checks prose locally. It points to phrases worth a second look, explains the rule behind each finding and scores the whole document. A high score means the rules found fewer problems. It tells you nothing about who wrote the text.

- Check a file in Terminal or connect an agent over MCP.
- Open a Markdown file in the [browser preview](#browser-preview) to see underlines, compare scoring profiles and edit the source.
- On a Mac, [see marks and scores in one Marked preview](#marked-on-mac) and keep writing in your editor.

[See the same draft before and after editing](#visualization).

## Quick start

Use Python 3.11+ and [uv](https://docs.astral.sh/uv/). For the [browser preview](#browser-preview) or [Marked](#marked-on-mac), clone the repository and run the commands below from its directory.

```sh
git clone https://github.com/mlgill/slop-sleuth.git
cd slop-sleuth
```

### Command line

Install the CLI from Git.

If you already have an earlier installation, follow the [migration guide](docs/get-started.md#migrate-an-existing-installation) to avoid command conflicts. For a fresh installation, run the following commands.

```bash
uv tool install --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth
slop-sleuth README.md
slop-sleuth --preset leadership-update -v status.md
slop-sleuth -t 60 docs/*.md
```

You can also run a single command without installing persistently via `uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth README.md`.

## Browser preview

Install [Pandoc](https://pandoc.org/installing.html). Run the following command and open the local URL it prints.

```sh
uv run experiments/font/browser.py draft.md
```

The browser renders the Markdown and follows external saves. Choose **Edit** to change the source. **Save** or **⌘S** writes to the selected file. If another editor saves while you have unsaved changes, Slop Sleuth keeps your draft and offers to load the saved version.

Omit the filename to try the [library workshop](examples/library-workshop/before.md) and [research collaboration](examples/collaboration/before.md) samples. Choose the edited version of either sample from the menu. No font installation is needed.

## Marked on Mac

Use Marked 3, Python 3.11+ and [uv](https://docs.astral.sh/uv/) with a built-in Marked style. The live preview embeds its font and stylesheet. You don’t need to install Apex or Pandoc, add a custom style or use Font Book. Install the standalone font only for other apps.

1. Run these commands from the repository root. Keep the clone in place. The last command prints two lines for Marked.

   ```sh
   uv sync --locked --no-dev
   printf 'cd "%s" && "%s/.venv/bin/python" -B -m experiments.font.marked\n%s/experiments/font/marked.js\n' "$PWD" "$PWD" "$PWD"
   ```

2. In [Marked Conductor](https://markedapp.com/help/Custom_Processor), add a **Preprocessor** named **Slop Sleuth**. Choose **Manually enabled**.
3. Paste the first line into **Run Command**. Use **Insert JavaScript File** to select the file on the second line. The script remembers your selections across saves.
4. Open your Markdown file in Marked and choose **Preview → Enable Custom Rule → Slop Sleuth**. Save in your editor to refresh the preview. [Try the workshop example](experiments/font/MARKED.md).

## Visualization

We used **All** font marks and **Baseline** scoring on two versions of a synthetic research announcement. The [original](examples/collaboration/before.md) has six paragraphs. The [revision](examples/collaboration/after.md) keeps most of the wording, replaces flagged phrases and varies the rhythm with one shorter sentence and one extra paragraph break.

| Measure | Before | After |
| --- | ---: | ---: |
| Words | 347 | 328 (5.5% shorter) |
| Findings | 26 | 0 |
| Engine penalty points | 53 | 0 |
| Font penalty points | 42 | 0 |
| Score | 0/100 | 100/100 |

A score of 100 means only that none of the configured patterns matched. It says nothing about writing quality or authorship.

To reproduce the comparison, run the [browser preview](#browser-preview) without a filename and select the research collaboration samples. The CLI’s `all` preset uses 38 rules and reports 25 findings and 51 points on this draft. Baseline adds a stock-phrase check that accounts for the extra finding and two points.

### Before editing

Hover over “unlock” to see its penalty. Open Findings for patterns the font cannot mark.

![Research announcement with red underlines, 26 findings and a score of 0/100](docs/assets/example-02-browser-before.png)

### After editing

The first sentence of paragraph 4 now stands alone as a five-word paragraph.

![Revised announcement with no findings and a score of 100/100](docs/assets/example-02-browser-after-minimal.png)

### Original draft in Marked

The [live preview](#marked-on-mac) shows the same engine score. This capture uses Marked’s Apex renderer and built-in GitHub style in WebKit.

![Single Marked preview with All and Baseline selected and the penalty for “unlock” visible](docs/assets/example-02-marked-before.png)

## Marks and scores

**Font marks** control the red underlines. **Default** marks stock wording such as “unlock” and “robust”. **Quality** marks wordy phrases such as “in order to”, clichés and redundant pairs. **All** combines both sets. Hover over a phrase to see its rule and penalty when the engine can locate it in the source. Findings counts every result. On a desktop, it lists unmarked passages, uncertain matches and document-wide patterns. Tab to the Findings summary to see the full list.

**Scoring profile** controls the penalties independently of the marks. **Baseline** uses 39 rules, including the stock phrase list. The other preview profiles keep 39 rules, apply the settings of the corresponding six-rule CLI preset and exclude code. **Casual** gives lighter penalties to wordy personal writing. **Professional** uses the email settings. **Leadership** checks for repeated passages as short as six words after just two occurrences. See [writing profiles](docs/writing-profiles.md) for the thresholds.

**Score** starts at 100. The engine weights penalties, increases the weight of certain repeated patterns and calculates points per 1,000 words. It rounds `100 × exp(−0.04 × weighted points per 1,000 words)` to the nearest integer. The penalty total and rate per 100 words use the selected profile’s penalties before the extra repetition adjustment.

**Font penalty points** count only patterns encoded in the font. Canvas measures each source line twice, with the profile’s spacing adjustments on and off. At a font size of 62.5 pixels, four extra pixels equal one point. The font cannot check document structure or count repeated passages. Marks follow the rendered text. A phrase split across two source lines can appear underlined when Markdown joins the lines, yet add no font points.

The [rule engine](#credits) comes from Eric W. Tramel’s slop-guard. Context’s Slop Sans inspired the separation of inline marks and passage feedback. Slop Sleuth compiles its pattern lists and profile penalties into [Literata](experiments/font/BENCHMARKS.md).

Try Leadership on the workshop draft. The engine counts 12 penalty points and scores it 23/100. The font counts 10 points from the patterns it knows. The revision scores 100/100 because no configured rule fired.

The browser uses Canvas to measure font points because hidden HTML spans lost multiword penalties in macOS WebKit. If the phrase check fails, the preview shows “unavailable”.

### What the font catches

On December 25, 2026, we compared exact character spans on [9,001 newspaper pages](benchmark/README.md#inputs-and-limits). We used the selectable marking font for coverage and timing, shaping each page as one text run. The browser measures the weighted font line by line. Recall asks how many eligible engine findings the font marked. Agreement asks how many marks matched an eligible finding. The reference is Slop Sleuth. No human graded these pages. The left panel shows recall and the right shows agreement. Initial Default is the original two-rule font.

![Recall and agreement for patterns compiled into each font](experiments/font/results/font-compiled-coverage.png)

| Marks | Rule families in font | Eligible recall | Mark agreement | Coverage of corresponding engine findings |
| --- | ---: | ---: | ---: | ---: |
| Default | 5 | 94.90% | 93.93% | 19.0% |
| Quality | 10 | 99.87% | 100% | 49.5% |
| All | 15 | 98.89% | 98.81% | 39.9% |

The [last column](experiments/font/results/font-comparison.png) includes all findings from the corresponding 24 Default, 15 Quality or 39 Baseline rules. All matched 40,536 of 101,594 distinct engine spans. Its 490 extra marks are disagreements. The engine can check context and count repeated phrases across the document.

Each median below covers 512 measurements on an Apple M4, four rounds on the same 128 pages. Times are in milliseconds per page.

| Marks | Engine with matching rule families | HarfBuzz shaping | Shaping and extracting marks |
| --- | ---: | ---: | ---: |
| Default | 2.74 | 9.20 | 10.09 |
| Quality | 9.82 | 3.43 | 4.30 |
| All | 11.68 | 11.41 | 12.48 |

Only Quality was faster with extraction. Engine timings include parsing, context checks, scoring and filtering matches to compiled spellings. Shaping omits explanations and browser layout.

On a separate 200-page sample, the font matched the engine’s raw penalties for compiled spellings on 182 pages per profile (91%). Those spellings accounted for 20.5% to 22.2% of total engine penalty points across profiles. See the [measurements, font credits and reproduction steps](experiments/font/BENCHMARKS.md).

## Optional annotations and sidebar reader

```sh
slop-sleuth --annotations --preset professional-email draft.md
```

[Annotation JSON](docs/annotations.md) omits the draft, its path and excerpts. The revision hash covers the original bytes, including line endings. Keep reports private. The standard `slop-sleuth -j` report can include source text and paths.

For a separate sidebar with clickable findings, install the [optional local reader](docs/reader.md) in a fresh environment.

```sh
uv venv --python 3.13 .reader
uv pip install --python .reader/bin/python 'slop-sleuth[viz] @ git+https://github.com/mlgill/slop-sleuth.git'
.reader/bin/slop-sleuth --viz --watch draft.md
```

The reader groups related findings by paragraph and shows the source beside them. Watch mode follows external changes. Add `--edit` for explicit saves.

## Optional paired windows

For jumps between a separate score window and the text, install Pandoc and use the CLI from [Quick start](#quick-start). The second command builds an optional app with Apple’s Command Line Tools.

```sh
slop-sleuth-pair --watch "My draft.md"
slop-sleuth-pair --install-app
```

Drop one Markdown or text file on **Slop Sleuth Marked** in your home Applications folder, or double-click the app to choose a file. [Setup and cleanup](docs/integrations.md) cover the private copies and the separate preprocessor.

## Add to your agent

Register the local stdio MCP server with Claude Code or Codex. Append `--preset writing_quality`, `--preset all`, `--preset casual`, or `-c /path/to/config.jsonl` if you want a non-default startup rule set.

Configure Claude Code with the CLI or `.mcp.json`.

```bash
claude mcp add slop-sleuth -- uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth-mcp
```

```json
{
  "mcpServers": {
    "slop-sleuth": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/mlgill/slop-sleuth.git", "slop-sleuth-mcp"]
    }
  }
}
```

Configure Codex with the CLI or `~/.codex/config.toml`.

```bash
codex mcp add slop-sleuth -- uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth-mcp
```

```toml
[mcp_servers.slop-sleuth]
command = "uvx"
args = ["--from", "git+https://github.com/mlgill/slop-sleuth.git", "slop-sleuth-mcp"]
```

To launch an installed binary directly without `uvx` on every startup, run `uv tool dir --bin` and point the client `command` at the absolute `slop-sleuth-mcp` path (avoid `~` in desktop client configs). For plugin launchers whose working directory differs from the caller workspace, pass `--require-absolute-paths`. See [docs/agents.md](./docs/agents.md) for dual-preset configurations.

## MCP tools and audience profiles

The MCP server exposes two read-only tools over stdio. Both accept an optional per-call `profile` argument that overrides the startup preset for that call.

| Tool | Signature | Behavior |
| :--- | :--- | :--- |
| `check_slop` | `(text, profile=None)` | Analyzes an inline string and returns structured results with matches and source context. |
| `check_slop_file` | `(file_path, profile=None)` | Reads UTF-8 text from disk and runs the same analysis. File errors can include paths. Enforces absolute paths when `--require-absolute-paths` is active. |

Keep MCP responses private. For reports without excerpts, use `--annotations`.

Select one of six presets with `--preset` in the CLI, MCP server, or hook, or with `profile` on an MCP call.

| Preset | Scope | Notes |
| :--- | :--- | :--- |
| `default` | Original 24 AI-slop rules | Lexical clichés, assistant tone, weasel words, Markdown overuse, rhythm, phrase reuse. |
| `writing_quality` | Opinionated prose style rules | Flags style-only issues with explicit `category` tagging. |
| `all` | `default` + `writing_quality` | Combined rule set with per-category counts. |
| `casual` | Brief, warm personal drafts | Uses a `-1` pattern penalty, strips code blocks, and emits semantic `review_requirements` at 50+ prose words. |
| `professional-email` | Direct external or team emails | Uses a `-2` pattern penalty, checks for a clear request or next steps, and emits semantic `review_requirements` at 50+ prose words. |
| `leadership-update` | Concise status and decision updates | Uses a `-2` pattern penalty, lowers the repeated-phrase threshold to 2 hits of 6–8 words, and checks outcome framing and evidence. |

A clean numeric score under an audience profile means no configured pattern triggered. Any returned `review_requirements` remain pending semantic review for the writing agent. See [docs/writing-profiles.md](./docs/writing-profiles.md) for rule details and the optional non-blocking `slop-sleuth-hook` Stop-event adapter.

## CLI reference (`slop-sleuth`)

```text
slop-sleuth [OPTIONS] INPUT [INPUT ...]
```

Each `INPUT` can be a file path, `-` for stdin, or a quoted inline string. Mixed batch runs evaluate valid inputs while propagating file/read errors through the exit code.

| Flag | Purpose |
| :--- | :--- |
| `--preset NAME` | Load one of the six packaged presets (`default`, `writing_quality`, `all`, `casual`, `professional-email`, `leadership-update`). Mutually exclusive with `--config`. |
| `-c`, `--config JSONL` | Load a custom JSONL rule configuration file. |
| `-t`, `--threshold SCORE` | Minimum passing score (0–100). Exits `1` when any input falls below `SCORE`. |
| `-v`, `--verbose` | Print individual violations with context and advice. |
| `-j`, `--json` | Emit JSON including `source` (raw inline/stdin string or file path). |
| `-q`, `--quiet` | Print only inputs that fail `--threshold`. |
| `-s`, `--score-only` | Print numeric scores only. |
| `--counts` | Append per-rule hit counts to the summary line. |

The command exits `0` when all inputs pass or no threshold is set, `1` when any input scores below `--threshold`, and `2` on input or config errors.

<details>
<summary><strong>CLI examples and output schema</strong></summary>

```bash
# Summary line per file
slop-sleuth draft.md
# => draft.md: 72/100 [light] (1843 words) *

# Inline text and stdin
slop-sleuth "This is some test text"
echo "Latency dropped from 180 ms to 95 ms." | slop-sleuth -

# JSON scripting and CI gate
slop-sleuth -j report.md | jq '.score'
slop-sleuth -q -t 60 docs/*.md

# Custom JSONL rules
slop-sleuth -c /path/to/config.jsonl draft.md
```

See [fitting custom rules](docs/fitting.md) and the [developer guide](docs/development.md).

CLI `--json` output and MCP tool responses share this schema. MCP omits `source`, and `violations[].type` is always `"Violation"`.

```text
source               CLI JSON only, raw inline/stdin text or full file path
score                0-100 integer
band                 "clean" | "light" | "moderate" | "heavy" | "saturated"
word_count           integer
violations           array of {type, rule, match, context, penalty, start, end}
counts               per-rule violation counts
total_penalty        sum of all penalty values
weighted_sum         after concentration multiplier
density              weighted_sum per 1000 words
advice               deduplicated advice strings
profile              selected preset name, or "custom" for startup --config
review_requirements  pending semantic criteria (empty for legacy presets)
```

</details>

## Scoring bands and rule coverage

| Score | Band | Typical interpretation |
| :--- | :--- | :--- |
| 80–100 | `clean` | Minimal or zero formulaic markers detected. |
| 60–79 | `light` | Minor tics that usually need quick spot edits. |
| 40–59 | `moderate` | Noticeable structural or lexical repetition. |
| 20–39 | `heavy` | Dense formulaic phrasing that needs a focused rewrite. |
| 0–19 | `saturated` | Severe AI-template markers throughout. |

The default rule set checks stock hype vocabulary, boilerplate phrases, assistant tone markers, unattributed weasel phrasing, AI self-disclosure, placeholders, bullet/blockquote/horizontal-rule density, mid-sentence keyword bolding, sentence rhythm, em-dash or colon overuse, contrast and setup-resolution tells, pithy fragments, repeated 4–8 word phrases, copula chains, extreme sentence length, aphoristic closers, and uneven paragraph cadence.

## Limitations

Slop Sleuth currently supports English only. A rule can flag a deliberate choice or miss an awkward passage. Use the findings to decide what to edit.

## Benchmark snapshot

On December 24, 2026, we ran Slop Sleuth and Eric W. Tramel’s slop-guard on the same 9,001 public-domain newspaper pages. The [measured revision](benchmark/README.md#inputs-and-limits) predates the package rename. The scoring rules are unchanged. The default scores matched on every page, with a median of 90. Neither project showed a consistent speed advantage. The charts show Slop Sleuth’s results. The relationship between word count and score was weak (Pearson’s r = −0.107).

![Distribution of Slop Sleuth default scores across 9,001 newspaper pages](benchmark/output/score_histogram.white.png)

![Default score against word count for each newspaper page](benchmark/output/score_vs_length_scatter.white.png)

We also timed each default rule on 128 of those pages. The chart highlights the four slowest rules in the longest group of pages. SlopWord skips its regular expression scan when a page contains no candidate words, so its timing can vary sharply between groups.

![Median time per rule in milliseconds for eight groups of increasing page length](benchmark/output/rule_compute_time_curves.png)

See the [results and reproduction steps](benchmark/README.md) for the comparison, all six presets, timing limits and [recorded data](benchmark/results).

### How often do the rules catch a style edit?

The [paired editing benchmark](benchmark/edits/README.md) uses 24 clear synthetic edits and six debatable ones. Both defaults flagged wording in two clear edits. The broader `all` preset flagged five and missed nineteen. Each flagged one clean counterpart. The audience profiles caught none of the clear edits. See the examples and limits before choosing a preset.

## Repository history

See the [issue and pull request map](HISTORY.md) for the original GitHub fork. The map links both archives and records the import boundary.

## Credits

Slop Sleuth builds on [Eric W. Tramel’s slop-guard](https://github.com/eric-tramel/slop-guard) and its contributors. It retains the rule engine, command line, Python API, MCP server and [MIT license](LICENSE). [Third-party notices](THIRD_PARTY_NOTICES.md) trace the semantic review work to Sam Havens and the report-only hook to Eric Tramel. Tramel also designed the newspaper and per-rule benchmarks. Slop Sleuth adds audience profiles and a revision-aware annotation format.

[Slop Sans by Context.dev](https://github.com/context-dot-dev/slopsans/blob/5773ac559bea48bc2d12abc88c2ef1474c092f9d/DESIGN.md) inspired the idea of keeping passage signals separate from underlined phrases.

### License and acknowledgements

Distributed under the [MIT License](./LICENSE). See [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md) for upstream PR attributions.

- [@secemp9](https://x.com/secemp9) for the original [anti-slop rubric](https://github.com/secemp9/rubrics/blob/main/special_ones/anti_slop_rubric.xml) and inspiration.
- [@myainotez](https://x.com/myainotez) for contributions and helpful discussions.
