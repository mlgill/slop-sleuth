# Copula Chain

Detect high copula-sentence density - an encyclopedic AI chain pattern.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/copula_chain.py)

## Flagged

- `"Python is a language. Lists are mutable. Dicts are mappings. Sets are` unordered. Tuples are immutable. Generators are lazy." Over half the sentences open with a copula verb.

## Not flagged

- `"Python handles this with generators. You can use a list comprehension.` This avoids materialising the whole sequence." Copula density stays well below the threshold.

## Severity

Medium; a single passage-level flag with concentrated penalty.

## Default configuration

- `min_sentences` = `6`
- `threshold` = `0.5`
- `penalty` = `-3`
