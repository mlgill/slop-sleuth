# Ecstatic Adjective

Detect vague high-praise adjectives.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/word/ecstatic_adjective.py)

## Flagged

- `"This is a wonderful, fantastic, mind-blowing release."` Stacked vague praise instead of any concrete property.
- `"An amazing improvement in throughput."` Praise without a number or named property.

## Not flagged

- `"Throughput rose 3.4x at the same p99 budget."` Concrete metric replaces the praise.
- `"The release closed 12 long-standing data corruption bugs."` Names what changed without rhetorical inflation.

## Severity

Low per hit; cumulative use signals promotional rather than reported prose. Skips entries already covered by SlopWordRule (stunning, breathtaking, captivating).

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-1`
