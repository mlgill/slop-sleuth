# Redundant Pair

Detect redundant word pairs where one word implies the other.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/redundant_pair.py)

## Flagged

- `"The cache was completely destroyed."` "Destroyed" already implies completeness.
- `"We need to revert back to the previous schema."` "Revert" already implies "back".

## Not flagged

- `"The cache was destroyed."` Single, sufficient verb.
- `"We need to revert to the previous schema."` Concise form.

## Severity

Low per hit; the redundant word is always a free deletion.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-1`
