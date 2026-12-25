# Cliche Phrase

Detect worn metaphorical clichés.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/cliche_phrase.py)

## Flagged

- `"Let's think outside the box and move the needle."` Stacks two corporate clichés in one breath.
- `"The cache hit rate is just the tip of the iceberg."` Reaches for a cliché instead of naming the underlying issue.

## Not flagged

- `"We can reduce p99 by batching writes; cache misses dominate the rest."` Concrete causes named directly.
- `"The lock contention pattern repeats across three subsystems."` Specific observation without metaphor.

## Severity

Medium per hit; clichés rarely add information their replacement sentence cannot.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-2`
