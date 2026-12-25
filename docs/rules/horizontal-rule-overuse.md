# Horizontal Rule Overuse

Detect overuse of horizontal rule separators.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/paragraph/horizontal_rule_overuse.py)

## Flagged

- `Repeated "---" lines between many short sections.` Divider count exceeds reasonable editorial use.
- `Alternating headers and horizontal rules throughout a brief note.` Layout feels scaffolded rather than authored.

## Not flagged

- `One divider between two major sections.` Limited structural use is acceptable.
- `Sectioning done with headings and paragraph transitions only.` No excessive visual separators.

## Severity

Low to medium; mostly a formatting signal unless heavily repeated.

## Default configuration

- `min_count` = `4`
- `penalty` = `-3`
