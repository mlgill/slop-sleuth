# Em Dash Density

Detect overuse of em dashes across a passage.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/em_dash_density.py)

## Flagged

- `"The plan works -- quickly -- and scales -- in production."` Multiple dash interruptions in a short span.
- `Frequent " -- " or unicode em dash usage above configured density.` Dash rate exceeds expected prose baseline.

## Not flagged

- `Occasional em dash used once for emphasis in a long section.` Stylistic punctuation remains moderate.
- `Punctuation primarily uses commas and periods with clear sentence flow.` No overreliance on dash cadence.

## Severity

Low to medium; stylistic alone, but meaningful when persistent.

## Default configuration

- `density_threshold` = `1.0`
- `penalty` = `-3`
- `words_basis` = `150.0`
