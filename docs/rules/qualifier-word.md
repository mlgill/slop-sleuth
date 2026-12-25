# Qualifier Word

Detect weakening qualifier words and phrases.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/word/qualifier_word.py)

## Flagged

- `"The fix is very fast and quite reliable."` Stacks weakeners instead of citing concrete metrics.
- `"It was sort of unclear what the impact was."` Uses a multi-word qualifier in place of a definite assessment.

## Not flagged

- `"The patch reduced p99 latency from 400 ms to 90 ms."` Concrete measurement with no hedging.
- `"Three retries succeeded; the fourth timed out."` Direct statement of outcome.

## Severity

Low per hit; cumulative penalty signals hedged or imprecise prose.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-1`
