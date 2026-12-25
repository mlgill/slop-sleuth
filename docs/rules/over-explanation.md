# Over Explanation

Detect over-explanation phrases that announce the obvious.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/over_explanation.py)

## Flagged

- `"Needless to say, retries should be idempotent."` Announces obviousness instead of just stating the rule.
- `"It is obvious that the cache hit rate matters."` Same pattern, longer.

## Not flagged

- `"Retries should be idempotent."` Direct statement.
- `"Cache hit rate dropped from 92% to 41%."` Concrete claim with a number.

## Severity

Medium per hit; almost always replaceable with the bare claim.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-2`
