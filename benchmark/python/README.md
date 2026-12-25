# Slop Sleuth on public-domain newspapers

For the separate comparison of editorial findings, audience profiles, offsets and reader costs, see the [editing benchmark](../edits/README.md).

Eric Tramel designed the [newspaper benchmark](https://github.com/eric-tramel/slop-guard/pull/90) and [per-rule timing experiment](https://github.com/eric-tramel/slop-guard/blob/7ef2113c52f1b4765287f90ac0741b2051d66fcb/benchmark/compute-time.py). The [MIT license](../../LICENSE) covers his code. All figures here come from [new measurements](results/).

## Scores

**The default scores matched on all 9,001 pages.** The mean paired difference and maximum absolute difference were both zero. The pages ranged from 22 to 7,483 words. Pearson’s correlation between default score and word count was −0.107.

| Project and preset | Mean | 10th percentile | Median | 90th percentile | Pages below 60 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Upstream default | 87.95 | 76 | 90 | 97 | 234 |
| Slop Sleuth default | 87.95 | 76 | 90 | 97 | 234 |
| Slop Sleuth `writing_quality` | 77.58 | 69 | 78 | 85 | 155 |
| Slop Sleuth `all` | 68.15 | 57 | 69 | 79 | 1,345 |
| Slop Sleuth `casual` | 96.20 | 93 | 96 | 100 | 1 |
| Slop Sleuth `professional-email` | 92.61 | 86 | 93 | 100 | 1 |
| Slop Sleuth `leadership-update` | 92.65 | 86 | 93 | 100 | 2 |

Only the default is shared. Both commits ship identical default settings and 24 default rules. Matching scores can still hide differences in individual findings, advice or metadata.

The five extra presets belong to Slop Sleuth. Presets vary in their rules, thresholds or penalties. The three audience profiles also mask code and can request semantic review. The benchmark recorded the numeric scores only. Newsprint gives little evidence about how well a profile serves email or status updates. A higher mean does not establish a better preset.

![Slop Sleuth score distribution](output/score_histogram.white.png)
![Score by page length](output/score_vs_length_scatter.white.png)

## Speed

**Neither default showed a consistent speed advantage.** The median paired difference (Slop Sleuth minus upstream) was −0.005 ms per page, or −0.05% by paired percentage. The four rounds had median differences of −0.067, −0.058, +0.012 and +0.092 ms.

| Default analysis | Median per page | 90th percentile |
| --- | ---: | ---: |
| Upstream | 11.521 ms | 18.455 ms |
| Slop Sleuth | 11.557 ms | 18.509 ms |

The table pools each project's times separately. Subtracting those two medians can give a different sign from the median of matched differences.

The script drew 136 distinct zero-based row numbers with CPython 3.13.17's `random.Random(7).sample(range(9001), 136)`. Each fresh process warmed up on the first eight and timed the next 128 in that order. Four paired rounds ran serially. Upstream went first in rounds 1 and 4, Slop Sleuth in 2 and 3. Each side has 512 measurements on 128 unique pages.

The script timed one default `analyze_text` call at a time with `perf_counter_ns`, including document construction, scoring and result creation. Imports, file reads, warmup, CLI startup, output and result disposal fall outside the interval. Garbage collection stayed on. Pairing by round and row gives the median of individual differences and the median of their ratios relative to upstream. Repeats share pages, so the observations are dependent. Core placement, clock speed and background load varied freely on one machine. Small differences may be noise.

![Warm rule timings by page length](output/rule_compute_time_curves.png)

The script timed all 24 default Slop Sleuth rules on the same 128 pages. Following Tramel’s method, the script reused one prepared document per input, disabled cyclic garbage collection and warmed up each rule once. It took the median of three timed `rule.forward` calls per page. It sorted pages by word count, split them into eight groups of 16 and plotted group medians on both axes. The four colored lines had the highest medians in the longest group. Cached document views and shared preparation mean the lines cannot be summed to estimate full latency.

Tramel's timing script generates word streams (seed 7, lengths 1–10,000 by default, one warmup and three repeats). The historical PNG does not identify its exact invocation. Here both length and content vary across real pages. For example, [SlopWordRule](../../src/slop_sleuth/rules/word/slop_word.py) skips a regular expression scan when it finds no candidate words. Its median can jump when the mix of pages changes. These curves cannot isolate the cost of adding words or establish a speedup over that figure.

## Inputs and limits

- [Slop Sleuth source](https://github.com/mlgill/slop-sleuth/tree/0996b23429c29b009b10718c36d60c9e7a236834) for the recorded run (`643f56a6`).
- [Upstream slop-guard](https://github.com/eric-tramel/slop-guard/tree/7ef2113c52f1b4765287f90ac0741b2051d66fcb) at `7ef2113c52f1b4765287f90ac0741b2051d66fcb`.
- [PleIAs/US-PD-Newspapers](https://huggingface.co/datasets/PleIAs/US-PD-Newspapers/tree/39dc0a2a0113609fdcc2f865a25a6d8bafd1f5e6), revision `39dc0a2a0113609fdcc2f865a25a6d8bafd1f5e6`, CC0-1.0. Pierre-Carl Langlais compiled this collection from Library of Congress Chronicling America scans. The benchmark used only `ak_albatross_ver01.parquet` (112,513,250 bytes, SHA-256 `4793ceb090143d6bfe2507a026e3eef3c406d98e33c4e7ae1f5bba129c3bf054`).
- Every row has a string in `text`. The benchmark used all 9,001 in file order, without cleaning, deduplication, truncation or random selection. Four processes scored each project's pages. The CSV column `words` is the default analyzer's word count. The histogram counts each integer score separately. The scatter includes every page, with overlapping points. Percentiles use NumPy's linear interpolation.

The shard spans November 23, 1898 to October 26, 1918. OCR errors, advertisements, columns and repeated material can affect the results. The upstream plot scripts default to 100,000 requested rows. [PR #90](https://github.com/eric-tramel/slop-guard/pull/90) used 9,001 and four workers, without pinning the dataset revision. The code also changed since [that refresh](https://github.com/eric-tramel/slop-guard/commit/93170d4fa1e067f90e6c25abb7b1fe91637ed42a).

That PR separately compared 57 human texts and 32 generated examples. The checkouts lack a reproducible manifest for those exact inputs. The fitting script also names this shard and defaults to 9,000 rows. The benchmark included no fitting or generation. Treat the shard as potentially familiar to the rules. These unlabeled scores measure rule behavior. They cannot give accuracy, authorship, or false-positive rates.

## Reproduce

The run used an Apple M2 Max, 96 GiB RAM, arm64 macOS 27.2.1, uv 0.14.0 and CPython 3.13.17. Each checkout used its frozen `uv.lock` without development dependencies (MCP 1.26.0). Analysis used `PYTHONHASHSEED=0`. Extraction and rendering used CPython 3.10.15, PyArrow 17.0.0, NumPy 1.26.4 and Matplotlib 3.9.2 (Agg). Script headers pin the supporting packages.

From the repository root, check the row pairs, print the statistics and redraw all seven PNGs from CSV files without downloading the corpus.

```sh
uv run --python 3.10.15 benchmark/python/plot.py
```

Run `sh benchmark/python/replay.sh` from a clean checkout to score the same pages with the current Python engine. The script downloads the pinned shard, compares all six score columns with the recorded Slop Sleuth results and writes fresh timings to a temporary directory. Timings vary by machine. The recorded comparison used the upstream implementation pinned above.

See [font benchmarks](../font/BENCHMARKS.md) for the comparison of OpenType marks with Python findings.
