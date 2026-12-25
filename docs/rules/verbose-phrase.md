# Verbose Phrase

Detect wordy phrases with shorter equivalents.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/verbose_phrase.py)

## Flagged

- `"We migrated in order to reduce cost."` Uses "in order to" where "to" suffices.
- `"Due to the fact that the disk was full, writes failed."` Uses "due to the fact that" where "because" suffices.

## Not flagged

- `"We migrated to reduce cost."` Uses the concise form already.
- `"Writes failed because the disk was full."` Uses "because" directly.

## Severity

Medium per hit; replacements are deterministic and unambiguous.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-2`
