# Passive Voice

Detect passive voice constructions with a two-tier confidence model.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/passive_voice.py)

## Flagged

- `"The migration was approved by the architecture council."` Tier 1: explicit agent makes the passive construction certain.
- `"The cache is invalidated. Logs are dropped. Errors are swallowed."` Tier 2: three be-verb + participle pairs trip the density gate.

## Not flagged

- `"The architecture council approved the migration."` Active rewrite of the same claim.
- `"She was born in 1962." / "The pattern is known for X."` Common false-positive idioms; participles deliberately excluded from the tier-2 list.

## Severity

Medium per hit; passive voice often hides who did what.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-2`
- `tier_two_min_hits` = `3`
