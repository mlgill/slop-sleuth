# Throat Clearing

Detect throat-clearing phrases that delay the actual point.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/throat_clearing.py)

## Flagged

- `"It should be pointed out that the index is unused."` Frames the claim instead of stating it.
- `"Truth be told, the migration regressed throughput."` Performative honesty preface delays the actual finding.

## Not flagged

- `"The index is unused."` States the claim directly.
- `"The migration regressed throughput by 12%."` Direct finding with a number.

## Severity

Medium per hit; the framing always wastes attention.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-2`
