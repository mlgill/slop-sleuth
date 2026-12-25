# Pretentious Word

Detect pretentious vocabulary with concrete plain-English replacements.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/word/pretentious_word.py)

## Flagged

- `"We will utilize a new methodology."` Uses "utilize" where "use" is shorter and clearer.
- `"Commence the aforementioned subsequent phase."` Stacks pretentious replacements for "start", "this", and "next".

## Not flagged

- `"Use the next phase of the rollout."` Plain English equivalents.
- `"The method runs in O(n)."` Domain term used precisely; no inflated synonym.

## Severity

Medium per hit; the replacement is usually a strict improvement.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-2`
