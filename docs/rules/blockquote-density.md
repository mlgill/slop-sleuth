# Blockquote Density

Detect excessive thesis-style blockquote usage.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/paragraph/blockquote_density.py)

## Flagged

- `Multiple consecutive lines starting with ">" for key arguments.` Heavy quote styling replaces integrated prose argumentation.
- `Repeated pull-quote sections throughout a short document.` Presentation style becomes formulaic.

## Not flagged

- `One short quotation used to cite a source.` Quote usage is limited and justified.
- `Code blocks and normal paragraphs without blockquote overuse.` Structural emphasis remains balanced.

## Severity

Medium; usually indicates a style issue rather than factual error.

## Default configuration

- `cap` = `4`
- `free_lines` = `2`
- `min_lines` = `3`
- `penalty_step` = `-3`
