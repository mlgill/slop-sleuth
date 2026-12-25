# Slop Word

Detect overused AI-associated slop words.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/word/slop_word.py)

## Flagged

- `"This is a crucial, groundbreaking paradigm for modern teams."` Uses stacked hype words instead of concrete claims.
- `"We can seamlessly leverage a robust framework to unlock outcomes."` Uses multiple stock verbs and adjectives common in template prose.

## Not flagged

- `"This patch removes an O(n^2) loop in the tokenizer."` Specific technical claim with no hype vocabulary.
- `"P95 latency dropped from 180 ms to 95 ms after batching writes."` Concrete measurement, not promotional phrasing.

## Severity

Low to medium per hit; repeated hits are stronger evidence of generic language and accumulate penalty quickly.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-2`
