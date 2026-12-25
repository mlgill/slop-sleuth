# Bold Term Bullet Run

Detect runs of bullets that start with bold terms.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/paragraph/bold_term_bullet_run.py)

## Flagged

- `"- **Reliability** ...\n- **Scalability** ...\n- **Security** ..."` Consecutive bold-term bullets create rigid templated structure.
- `Numbered items where each starts with a bold label.` Repetitive lead-term pattern dominates the section.

## Not flagged

- `A short list with plain bullet text and no bold lead labels.` List exists without the specific template shape.
- `Paragraph text with occasional inline bold for emphasis.` Bold usage is not tied to repetitive bullet starts.

## Severity

Medium to high when long runs appear in the same section.

## Default configuration

- `min_run_length` = `3`
- `penalty` = `-5`
