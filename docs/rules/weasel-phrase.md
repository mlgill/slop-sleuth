# Weasel Phrase

Detect unattributed weasel phrases.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/weasel_phrase.py)

## Flagged

- `"Many believe this framework is the future."` Uses anonymous consensus instead of evidence.
- `"Studies show the feature improves trust."` Claims research support without any citation context.

## Not flagged

- `"A 2024 ACM paper reports a 12 percent error reduction."` Provides concrete source context.
- `"We expect lower error rates based on last quarter's logs."` Owns the claim and basis directly.

## Severity

Medium; each hit indicates weak attribution and rhetorical padding.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-2`
