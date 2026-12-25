# Slop Sleuth

![A tiny detective inspecting a paragraph](docs/assets/sleuth.svg)

[![CI](https://github.com/mlgill/slop-sleuth/actions/workflows/ci.yml/badge.svg)](https://github.com/mlgill/slop-sleuth/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CLI and MCP](https://img.shields.io/badge/interfaces-CLI%20%7C%20MCP%20%7C%20Hook-0A66C2)](#command-line-and-agents)
[![Hosts](https://img.shields.io/badge/hosts-Claude%20Code%20%7C%20Codex-6E56CF)](#command-line-and-agents)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](./LICENSE)

Slop Sleuth checks prose locally. It points to phrases worth a second look, explains the rule behind each finding and scores the whole document. A high score means the rules found fewer problems. It tells you nothing about who wrote the text.

## Browser preview

| Original | Edited |
| --- | --- |
| ![Draft with 26 findings and a score of 0](docs/assets/example-02-browser-before.png) | ![Revision with no findings and a score of 100](docs/assets/example-02-browser-after-minimal.png) |

The [original announcement](examples/collaboration/before.md) has 347 words. The [revision](examples/collaboration/after.md) keeps 328. With All marks and Baseline scoring, the original has 53 penalty points. The font counts 42 of them. Both totals fall to zero in the revision.

Use Python 3.11 or later, [uv](https://docs.astral.sh/uv/) and [Pandoc](https://pandoc.org/installing.html). From a source checkout, run the preview and open the local URL it prints.

```sh
git clone https://github.com/mlgill/slop-sleuth.git
cd slop-sleuth
uv run slop-sleuth-browser examples/library-workshop/before.md
```

Pass your own Markdown file or omit the filename to try the [examples](examples/README.md). For editing, choose a UTF-8 draft up to 100,000 bytes. You must own the file and its folder. Use a folder without shared write access and a path without symbolic links. The file must have only one hard link. Choose Edit to change the source, then **Save** or ⌘S on Mac to write it back. The preview follows external saves and keeps any unsaved draft if the file changes.

## Marked on Mac

![Marked preview showing the penalty for “unlock”](docs/assets/example-02-marked-before.png)

Marked uses the font for the red underlines and Python for the score. This preview uses Marked’s [Apex renderer](https://github.com/ApexMarkdown/apex) and built-in GitHub style in WebKit.

Use Marked 3, Python 3.11 or later and uv. The preview embeds its font and styles. You can skip Pandoc, Font Book, custom styles and a separate Apex installation.

1. From the repository root, run these commands. Keep the checkout in place.

   ```sh
   uv sync --locked --no-dev
   .venv/bin/python -m slop_sleuth_reader.font.marked --setup
   ```

2. In [Marked Conductor](https://markedapp.com/help/Custom_Processor), add a **Preprocessor** named **Slop Sleuth** and choose **Manually enabled**.
3. Copy the command printed under **Run Command** into that field. Use **Insert JavaScript File** to select the file at the printed path. The script keeps your selections across saves.
4. Open a Markdown file and choose **Preview → Enable Custom Rule → Slop Sleuth**. Save in your editor to refresh Marked. [Try the workshop draft](docs/marked.md).

## Marks and scores

**Font marks** control the red underlines. **Default** marks stock wording such as “unlock” and “robust”. **Quality** marks wordy phrases such as “in order to”, clichés and redundant pairs. **All** combines both sets. Hover over a phrase to see its rule and penalty when the engine can locate it in the source. Findings counts every result. On a desktop, it lists unmarked passages, uncertain matches and document-wide patterns. Tab to the Findings summary to see the full list.

**Scoring profile** controls the penalties independently of the marks. **Baseline** uses 39 rules, including the stock phrase list. The other preview profiles keep 39 rules, apply the settings of the corresponding six-rule CLI preset and exclude code. **Casual** gives lighter penalties to wordy personal writing. **Professional** uses the email settings. **Leadership** checks for repeated passages as short as six words after just two occurrences. See [writing profiles](docs/writing-profiles.md) for the thresholds.

**Score** starts at 100. The engine weights penalties, increases the weight of certain repeated patterns and calculates points per 1,000 words. It rounds `100 × exp(−0.04 × weighted points per 1,000 words)` to the nearest integer. The penalty total and rate per 100 words use the selected profile’s penalties before the extra repetition adjustment.

In the browser preview, **Font penalty points** count only patterns encoded in the font. Canvas measures each source line twice, with the profile’s spacing adjustments on and off (hidden HTML spans lost multiword penalties in macOS WebKit). At 62.5 pixels, four extra pixels equal one point. If the phrase check fails, the preview shows “unavailable”. The font cannot check document structure or count repeated passages, and marks follow rendered text, so a phrase split across two source lines can appear underlined without adding font points.

Try Leadership on the workshop draft. The engine counts 12 penalty points and scores it 23/100, while the font counts 10 points from the patterns it knows. The revision scores 100/100 because no configured rule fired. On the original announcement, the CLI’s `all` preset runs 38 rules (25 findings, 51 penalty points). Baseline adds the stock-phrase check for 26 findings and 53 points.

| Score | Band |
| --- | --- |
| 80–100 | Clean |
| 60–79 | Light |
| 40–59 | Moderate |
| 20–39 | Heavy |
| 0–19 | Saturated |

## Command line and agents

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

Use `check_slop` for text or `check_slop_file` for a file. See [agent setup](docs/agents.md), [CLI usage](docs/get-started.md), [annotations](docs/annotations.md) and the [optional sidebar reader](docs/reader.md).

## How closely the font matches Python

![Share of Python findings marked across each full rule set](benchmark/font/results/font-comparison.png)

The sample covers [9,001 newspaper pages](benchmark/README.md#inputs-and-limits) from one collection of uncorrected OCR (1898–1918). Default reproduced 19.0% of the distinct spans Python flagged with 24 rules, Quality 49.5% with 15 and All 39.9% with 39. Quality adds the stock-phrase rule (`substantial_prose_style`) to the 14 rules in `writing_quality`. The engine also evaluates context and document-wide patterns.

![Exact matches, missed findings and extra font marks](benchmark/font/results/font-compiled-coverage.png)

Restricting the comparison to spellings encoded in each setting changes the denominator. For All, the font matched 40,536 of 40,989 Python findings on the left. On the right, those same matches account for 40,536 of 41,026 font marks. The 490 extra marks are disagreements with Python.

![Median processing time per page in milliseconds](benchmark/font/results/font-parity-timing.png)

Each bar shows the median for four rounds on the same 128 pages on an Apple M4. Python ran the corresponding 5, 10 or 15 rule families, including scoring and filtering to the spellings in the font. HarfBuzz shaped each page as one text run using `SlopSleuthSelect.ttf`. The chart measures processing, excluding browser layout and painting. With mark extraction, the median time was lower than Python’s for Quality, similar for All and higher for Default.

In a separate HarfBuzz test, the weighted font matched Python’s raw penalties for encoded patterns on 182 of 200 sampled pages in each profile. The same 18 pages differed each time, with 42 points of absolute error per profile. Those patterns accounted for 20.5% to 22.2% of total Python penalty points. See [measurements, font credits and reproduction](benchmark/font/BENCHMARKS.md) and the [editing benchmark](benchmark/edits/README.md).

## Limitations

Slop Sleuth checks English only. The browser preview was tested in WebKit on macOS. Marked requires a Mac. A rule can flag a phrase you meant to use or miss an awkward passage. Use the findings to decide what to edit.

## Credits

Slop Sleuth builds on [Eric W. Tramel’s slop-guard](https://github.com/eric-tramel/slop-guard) and its contributors. It retains the rule engine, command line, Python API, MCP server and [MIT license](LICENSE). [Third-party notices](THIRD_PARTY_NOTICES.md) trace the semantic review work to Sam Havens and the report-only hook to Eric Tramel. Tramel also designed the newspaper and per-rule benchmarks. Slop Sleuth adds audience profiles and a revision-aware annotation format.

[Slop Sans by Context.dev](https://github.com/context-dot-dev/slopsans/blob/5773ac559bea48bc2d12abc88c2ef1474c092f9d/DESIGN.md) inspired the idea of keeping passage signals separate from underlined phrases.

The review font derives from [Literata](benchmark/font/BENCHMARKS.md) under the [SIL Open Font License](src/slop_sleuth_reader/font/OFL.txt).

### License and acknowledgements

Distributed under the [MIT License](./LICENSE). See [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md) for upstream PR attributions.

- [@secemp9](https://x.com/secemp9) for the original [anti-slop rubric](https://github.com/secemp9/rubrics/blob/main/special_ones/anti_slop_rubric.xml) and inspiration.
- [@myainotez](https://x.com/myainotez) for contributions and helpful discussions.
