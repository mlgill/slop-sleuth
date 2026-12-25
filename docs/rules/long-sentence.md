# Long Sentence

Detect moderately long sentences with a per-document cap.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/long_sentence.py)

## Flagged

- `A single sentence of 45 words chaining several clauses with commas and` conjunctions instead of breaking into shorter statements.

## Not flagged

- `"The update shipped on Tuesday."` Short, direct sentence.
- `A passage where every sentence stays under the configured threshold.`

## Severity

Medium per hit, capped at ``max_hits`` so one bad section can't saturate the score on its own.

## Default configuration

- `max_hits` = `5`
- `min_words` = `40`
- `penalty` = `-2`
