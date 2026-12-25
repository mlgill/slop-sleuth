# Exclamation Density

Detect excessive exclamation marks across a passage.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/exclamation_density.py)

## Flagged

- `"We shipped it! It works! Amazing!"` Three exclamations across 7 words.

## Not flagged

- `"We shipped it. It works. The release closed 12 bugs."` Period-only punctuation.

## Severity

Medium when over threshold; one violation per passage.

## Default configuration

- `density_threshold` = `1.0`
- `penalty` = `-3`
- `words_basis` = `150.0`
