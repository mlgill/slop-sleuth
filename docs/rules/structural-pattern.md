# Structural Pattern

Detect listicle-like structural patterns in paragraphs.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/paragraph/structural_pattern.py)

## Flagged

- `"**Problem:** ... **Solution:** ... **Result:** ..."` Repeated bold-header blocks produce rigid listicle framing.
- `"Reliable, scalable, and maintainable."` Triadic pattern used repeatedly creates synthetic cadence.

## Not flagged

- `"The section opens with one heading followed by normal paragraphs."` Uses structure, but not repetitive patterning.
- `"The system is reliable and maintainable at this workload."` Natural phrasing without triadic slogan cadence.

## Severity

Medium to high when multiple structural signals co-occur.

## Default configuration

- `bold_header_min` = `3`
- `bold_header_penalty` = `-5`
- `bullet_run_min` = `6`
- `bullet_run_penalty` = `-3`
- `context_window_chars` = `60`
- `triadic_advice_min` = `3`
- `triadic_penalty` = `-1`
- `triadic_record_cap` = `5`
