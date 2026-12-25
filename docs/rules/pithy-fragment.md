# Pithy Fragment

Detect short evaluative pivot fragments.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/pithy_fragment.py)

## Flagged

- `"Simple, but powerful."` Short evaluative fragment with pivot conjunction.
- `"Fast, yet reliable."` Compact slogan-like pivot pattern.

## Not flagged

- `"The service is simple to run but expensive at peak load."` Full sentence with concrete tradeoff detail.
- `"It is fast and reliable in this benchmark."` Plain claim without fragment-style punch line.

## Severity

Low to medium; mostly stylistic alone, stronger when clustered.

## Default configuration

- `max_sentence_words` = `6`
- `penalty` = `-2`
- `record_cap` = `3`
