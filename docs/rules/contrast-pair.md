# Contrast Pair

Detect repeated contrast constructions that stage a binary opposition.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/contrast_pair.py)

## Flagged

- `"This is focus, not frenzy."` Uses the targeted "A, not B" shape.
- `"The platform is not only fast but also reliable."` Uses the staged "not only X but Y" frame.

## Not flagged

- `"This approach prioritizes focus over speed."` Contrast exists, but not in the repetitive pattern form.
- `"The design reduces complexity while improving clarity."` Balanced comparison without slogan-like structure.

## Severity

Low per instance, medium when repeated frequently in one passage.

## Notes

Detection is purely pattern-based — legitimate contrasts may still be flagged when density exceeds the configured threshold. Adjust `advice_min` to tune when summary advice appears.

## Default configuration

- `advice_min` = `2`
- `context_window_chars` = `60`
- `penalty` = `-1`
- `record_cap` = `5`
