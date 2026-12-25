# Closing Aphorism

Detect moralizing or generalizing closing sentences.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/closing_aphorism.py)

## Flagged

- `"Ultimately, it is our choices that define the system we build."` Abstract generalization that wraps up abstractly with "ultimately".
- `"That's the real challenge in any distributed system."` "That's the X" closing flourish.

## Not flagged

- `"The build finished in 4.2 seconds."` Specific and concrete - no moral framing.
- `"We shipped it on Friday."` Concrete action, not an abstraction.

## Severity

Low; fires at most once per passage on the closing sentence only.

## Default configuration

- `min_sentences` = `4`
- `penalty` = `-4`
