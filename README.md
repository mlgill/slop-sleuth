# Slop Sleuth

![A tiny detective inspecting a paragraph](docs/assets/sleuth.svg)

[![CI](https://github.com/mlgill/slop-sleuth/actions/workflows/ci.yml/badge.svg)](https://github.com/mlgill/slop-sleuth/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CLI and MCP](https://img.shields.io/badge/interfaces-CLI%20%7C%20MCP%20%7C%20Hook-0A66C2)](#python-only)
[![Hosts](https://img.shields.io/badge/hosts-Claude%20Code%20%7C%20Codex-6E56CF)](#python-only)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](./LICENSE)

Slop Sleuth checks your writing locally. See flagged phrases and your score update as you edit in a browser or save a draft in [Marked](https://markedapp.com/) on Mac. Scores are not a definitive indicator of whether text was written by a human or AI.

## Browser preview

| Original | Edited |
| --- | --- |
| ![Draft with 26 findings and a score of 0](docs/assets/example-02-browser-before.png) | ![Revision with no findings and a score of 100](docs/assets/example-02-browser-after-minimal.png) |

Use Python 3.11 or later and [uv](https://docs.astral.sh/uv/). Both previews share one checkout.

```sh
git clone https://github.com/mlgill/slop-sleuth.git
cd slop-sleuth
uv sync --locked --no-dev
```

For the browser, install [Pandoc](https://pandoc.org/installing.html). Run the command below and open the local URL it prints.

```sh
uv run slop-sleuth-browser examples/library-workshop/before.md
```

Pass a UTF-8 Markdown file up to 100,000 bytes or omit the filename to try the examples. Choose Edit to change the source, then Save or ⌘S on Mac. The preview follows external saves and keeps unsaved edits if the file changes. You can read a draft even when the editor cannot safely replace it.

## Marked on Mac

![Marked preview showing the penalty for “unlock”](docs/assets/example-02-marked-before.png)

Marked 3 uses the same checkout and font as the browser. The font marks phrases in red and Python calculates the overall score.

Run `pwd` in your Slop Sleuth checkout. Replace `/Users/you/slop-sleuth` in both examples below with the path it prints.

| Conductor setup |
| --- |
| 1. Choose Marked → Settings → Processor → Custom Rules to open [Conductor](https://markedapp.com/help/Custom_Processor).<br>2. Add Slop Sleuth, select Pre and check Enabled. Remove any filename condition. Keep only Manually enabled.<br>3. Click + Action and choose Run Command. Add Insert JavaScript File the same way, in that order. Use the values below. |
| ![Slop Sleuth with Pre and Enabled selected, Manually enabled as the only condition, Run Command first and Insert JavaScript File second](docs/assets/marked-conductor.png)<br>*Anonymized screenshot with fields widened to show both example paths.* |

**Run Command** runs the installed Marked module. The setup command `uv sync --locked --no-dev` creates `.venv` locally and installs Slop Sleuth there. Keep the quotes around the path.

```sh
"/Users/you/slop-sleuth/.venv/bin/python" -B -m slop_sleuth_reader.font.marked
```

**Insert JavaScript File** uses [marked.js](src/slop_sleuth_reader/font/marked.js) from the repository.

```text
/Users/you/slop-sleuth/src/slop_sleuth_reader/font/marked.js
```

Open your draft in Marked and choose **Preview → Enable Custom Rule → Slop Sleuth**. Save in your editor to refresh the preview.

[Try the workshop draft](docs/marked.md).

## Marks and scores

**Font marks** control the red underlines. **Default** marks words and phrases from the [original rule engine](#credits), including “unlock” and “robust”. **Quality** marks wordy phrases such as “in order to”, clichés and redundant pairs. **All** combines both sets. Hover over a phrase to see its rule and penalty when the engine can locate it in the source. Findings counts every result. On a desktop, it lists unmarked passages, uncertain matches and document-wide patterns. Tab to the Findings summary to see the full list.

**Scoring profile** controls the penalties independently of the marks. **Baseline** uses 39 rules, including the stock phrase list. The other preview profiles keep 39 rules, apply the settings of the corresponding six-rule CLI preset and exclude code. **Casual** gives lighter penalties to wordy personal writing. For work email, **Professional** doubles the penalty from one point to two for each of the six profile rules, including wordy phrases, clichés and redundant pairs. Both flag a repeated four-to-eight-word phrase on its third occurrence. **Leadership** checks for repeated passages as short as six words after just two occurrences. See [writing profiles](docs/writing-profiles.md) for the thresholds.

**Score** starts at 100. The engine weights penalties, increases the weight of certain repeated patterns and calculates points per 1,000 words. It rounds `100 × exp(−0.04 × weighted points per 1,000 words)` to the nearest integer. The penalty total and rate per 100 words use the selected profile’s penalties before the extra repetition adjustment.

In the browser preview, **Font penalty points** count only patterns encoded in the font. Canvas measures each source line twice, with the profile’s spacing adjustments on and off (hidden HTML spans lost multiword penalties in macOS WebKit). At 62.5 pixels, four extra pixels equal one point. If the phrase check fails, the preview shows “unavailable”. The font cannot check document structure or count repeated passages, and marks follow rendered text, so a phrase split across two source lines can appear underlined without adding font points.

The CLI’s `all` preset runs 38 rules. Baseline adds a stock-phrase check. Only Python evaluates paragraph structure and repetition across a document.

| Score | Band |
| --- | --- |
| 80–100 | Clean |
| 60–79 | Light |
| 40–59 | Moderate |
| 20–39 | Heavy |
| 0–19 | Saturated |

## Python only

The CLI and MCP server use the Python engine for all detection and scoring. Neither requires fonts or Pandoc.

```sh
uv tool install --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth
slop-sleuth --help
slop-sleuth --preset all --threshold 60 draft.md
```

`--help` lists options and presets. A score below 60 gives exit code 1. The threshold leaves the score unchanged. The default preset checks 24 rules. `writing_quality` covers 14 more. [Audience presets](docs/writing-profiles.md) cover casual writing, professional email and leadership updates.

Register the installed server with your agent.

```sh
codex mcp add slop-sleuth -- slop-sleuth-mcp
# Or use Claude Code
claude mcp add slop-sleuth -- slop-sleuth-mcp
```

Use `check_slop` for text or `check_slop_file` for a file. See [agent setup](docs/agents.md), [CLI usage](docs/cli.md), [annotations](docs/annotations.md) and the [optional sidebar reader](docs/reader.md).

[Fit a custom Python configuration](docs/fitting.md) to examples of your writing. This leaves the fonts and preview profiles unchanged.

## Font vs. Python

### Detection agreement

![Confusion matrices for Default, Quality and All](benchmark/font/results/detection-agreement.png)

The test compares font marks with Python findings for the same rules and spellings on [9,001 newspaper pages](benchmark/python/README.md#inputs-and-limits). A match requires the same page and exact character range. True negatives are undefined in this span-level comparison.

| Font marks | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| Default | 93.93% | 94.90% | 94.41% |
| Quality | 100.00% | 99.87% | 99.94% |
| All | 98.81% | 98.89% | 98.85% |

Precision is the share of font marks that matched Python findings. Recall is the share of Python findings the font matched. F1 is their harmonic mean. These metrics measure agreement with the Python engine, not human judgments of writing quality. [CoNLL-2003](https://aclanthology.org/W03-0419/) used exact matches to evaluate named entities.

### Processing time

![Median milliseconds per page](benchmark/font/results/processing-time.png)

Python was faster for Default. The font was faster for Quality. For All, the median times were close at 11.68 ms per page for Python, 11.41 ms for font shaping and 12.48 ms for shaping plus locating the marks.

Each bar shows the median for 128 pages timed four times on an Apple M4. Python ran the corresponding rules, scored the text and filtered findings to the font’s spellings. The test used SlopSleuthSelect in one pass per page. The browser uses a weighted font one line at a time. These timings exclude drawing the page. See the [methods and measured data](benchmark/font/BENCHMARKS.md).

[Python benchmarks and editing tests](benchmark/README.md) cover the engine and optional sidebar.

## Limitations

Slop Sleuth checks English only. The browser preview was tested in WebKit on macOS. Marked requires a Mac. A rule can flag a phrase you meant to use or miss an awkward passage. Use the findings to decide what to edit.

## Credits

Slop Sleuth builds on [Eric Tramel’s slop-guard](https://github.com/eric-tramel/slop-guard) and its contributors. It retains the rule engine, command line, Python API, MCP server and [MIT license](LICENSE). [Third-party notices](THIRD_PARTY_NOTICES.md) trace the semantic review work to Sam Havens and the report-only hook to Eric Tramel. Tramel also designed the newspaper and per-rule benchmarks. Slop Sleuth adds audience profiles and a revision-aware annotation format.

[Slop Sans by Context.dev](https://github.com/context-dot-dev/slopsans/blob/5773ac559bea48bc2d12abc88c2ef1474c092f9d/DESIGN.md) inspired the idea of keeping passage signals separate from underlined phrases.

The review font derives from [Literata](benchmark/font/BENCHMARKS.md) under the [SIL Open Font License](src/slop_sleuth_reader/font/OFL.txt).

### License and acknowledgements

Distributed under the [MIT License](./LICENSE). See [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md) for upstream PR attributions.

- [@secemp9](https://x.com/secemp9) for the original [anti-slop rubric](https://github.com/secemp9/rubrics/blob/main/special_ones/anti_slop_rubric.xml) and inspiration.
- [@myainotez](https://x.com/myainotez) for contributions and helpful discussions.
