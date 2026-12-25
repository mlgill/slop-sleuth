# Setup Resolution

Detect setup-resolution rhetorical flips.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/setup_resolution.py)

## Flagged

- `"This is not about tooling. It is about discipline."` Classic setup then immediate reframing resolution.
- `"It is not random; it is deliberate."` Same flip pattern with compressed punctuation.

## Not flagged

- `"The problem is tooling and team discipline."` States both ideas directly without staged reversal.
- `"This approach emphasizes discipline over tooling."` Comparative statement without setup-resolution cadence.

## Severity

Medium; repeated occurrences strongly suggest formulaic generation.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-3`
- `record_cap` = `5`
