# Placeholder

Detect unfinished placeholder markers.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/placeholder.py)

## Flagged

- `"[insert source citation]"` Placeholder was left unresolved in final prose.
- `"Contact: [your email here]"` Template token is present instead of real content.

## Not flagged

- `"Contact: security@example.com"` Real value is present and complete.
- `"The appendix lists all citations."` No unresolved placeholder syntax.

## Severity

High for publication quality; placeholders are explicit unfinished content and should generally be fixed before release.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-5`
