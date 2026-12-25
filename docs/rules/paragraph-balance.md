# Paragraph Balance

Detect suspiciously uniform paragraph lengths.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/paragraph_rhythm.py)

## Flagged

- `A multi-paragraph essay where every paragraph is 40-50 words.` Both rules would flag the near-identical lengths.

## Not flagged

- `A passage with one two-sentence paragraph and one eight-sentence sprawl.` The high length variance passes both rules cleanly.

## Severity

Low to medium; stronger when combined with other rhythm signals.

## Two complementary rules are provided

ParagraphBalanceRule  -  fires when the shortest body paragraph is more than a configured fraction of the longest (min/max ratio too high). ParagraphCVRule  -  fires when the coefficient of variation of all paragraph word-counts falls below a threshold (low spread = formulaic rhythm).

## Default configuration

- `min_body_paragraphs` = `3`
- `balance_threshold` = `0.7`
- `penalty` = `-6`
