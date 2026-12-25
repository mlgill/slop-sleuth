# Emoji In Prose

Detect emoji embedded in prose.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/emoji_in_prose.py)

## Flagged

- `"We shipped it 🚀 and the team is thrilled 🎉."` Decorative emoji punctuation in plain prose.

## Not flagged

- `"We shipped it and the team is satisfied with the result."` No emoji in prose.

## Severity

Medium per hit; emoji in prose nearly always replace a more specific written claim.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-3`
