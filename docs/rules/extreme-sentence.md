# Extreme Sentence

Detect extremely long run-on sentences.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/extreme_sentence.py)

## Flagged

- `A single sentence of 90 words chaining subordinate clause after subordinate` clause with commas and conjunctions. The sheer length signals generated rather than drafted prose.

## Not flagged

- `"The update shipped on Tuesday." - short, direct sentence.`
- `A passage where every sentence stays under 40 words.`

## Severity

Medium; each hit adds structural evidence of generated text.

## Default configuration

- `min_words` = `140`
- `penalty` = `-5`
