# Foreign Phrase

Detect foreign and Latin phrases with plain-English equivalents.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/foreign_phrase.py)

## Flagged

- `"Per se, the migration was successful."` Uses "per se" where "by itself" reads more directly.
- `"We need an ad hoc fix vis-a-vis the regression."` Stacks two unnecessary borrowings.

## Not flagged

- `"By itself, the migration was successful."` Plain English equivalent.
- `"We need an improvised fix for the regression."` Direct phrasing.

## Severity

Low per hit; the penalty is light because some technical writing legitimately uses these terms.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-1`
