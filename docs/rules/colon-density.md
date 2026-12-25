# Colon Density

Detect elaboration-colon overuse in prose passages.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/colon_density.py)

## Flagged

- `"Key point: we should retry: then back off: then log."` Multiple prose colons create a formulaic explanatory cadence.
- `Repeated mid-sentence "X: y..." patterns throughout one passage.` Elaboration punctuation becomes excessive.

## Not flagged

- `"https://example.com:443" and JSON snippets in code fences.` Technical colons are excluded from scoring logic.
- `Occasional colon in a heading-like sentence.` Limited use remains within normal prose style.

## Severity

Low to medium; punctuation style signal that compounds with others.

## Default configuration

- `density_threshold` = `1.5`
- `penalty` = `-3`
- `words_basis` = `150.0`
