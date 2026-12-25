# Phrase Reuse

Detect repeated long n-gram phrase reuse.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/phrase_reuse.py)

## Flagged

- `Repeating "at the end of the day" many times in one document.` Same phrase recurs instead of varied expression.
- `Reusing a 4-8 word clause across multiple paragraphs.` Long repeated n-grams suggest copy-pattern generation.

## Not flagged

- `Repeating short stopword-heavy fragments like "in the end".` Common function phrases are filtered or suppressed.
- `Using related ideas with different wording across sections.` Semantic repetition without lexical cloning is acceptable.

## Severity

Medium to high; repeated long phrases are strong formulaicity signals.

## Default configuration

- `penalty` = `-1`
- `record_cap` = `5`
- `repeated_ngram_max_n` = `8`
- `repeated_ngram_min_count` = `3`
- `repeated_ngram_min_n` = `4`
