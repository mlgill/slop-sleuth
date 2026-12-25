# Rhythm

Detect monotonous sentence-length rhythm.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/rhythm.py)

## Flagged

- `A long paragraph where nearly every sentence has similar token length.` Low variation creates flat, synthetic rhythm.
- `Five to ten sentences all around the same size and pacing.` Statistical variance falls below the configured threshold.

## Not flagged

- `Mixed sentence lengths with short emphatic lines and longer explanation.` Natural rhythm diversity is present.
- `A concise note with too few sentences for robust rhythm inference.` Rule does not apply when sample size is small.

## Severity

Medium; a useful style signal that is stronger with other findings.

## Default configuration

- `cv_threshold` = `0.3`
- `min_sentences` = `5`
- `penalty` = `-5`
