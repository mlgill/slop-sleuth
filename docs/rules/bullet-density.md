# Bullet Density

Detect bullet-heavy document formatting.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/paragraph/bullet_density.py)

## Flagged

- `A section where most lines begin with "-", "*", or numbered bullets.` High bullet ratio indicates list dominance.
- `A long checklist with minimal paragraph text.` Formatting overwhelms narrative flow.

## Not flagged

- `One short bullet list embedded in otherwise normal prose.` Bullets are used sparingly for clarity.
- `Paragraph-only explanatory text.` No list dominance.

## Severity

Medium to high depending on how much of the passage is list-form.

## Default configuration

- `penalty` = `-8`
- `ratio_threshold` = `0.4`
