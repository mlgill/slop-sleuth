# Substantial Prose Style

Check substantial prose and request contextual review.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/passage/substantial_prose_style.py)

## Flagged

- `"Bottom line: this is a game-changing solution."` Announces the conclusion and praises the work without evidence.

## Not flagged

- `"The report that I sent today includes the artifact provenance."` Uses ordinary grammar and contextually useful technical terms.

## Severity

Configurable per phrase. Semantic review does not change the score. Adapted from Sam Havens’s MIT-licensed substantial prose rule in PR 125. See THIRD_PARTY_NOTICES.md for the source revision and scope of adaptation.

## Casual configuration

- `context_window_chars` = `80`
- `min_words` = `50`
- `penalty` = `-1`
- `phrase_min_words` = `10`
- `phrases` = `['bottom line:', 'in short:', "here's the thing", 'here is the thing', "it's worth noting", 'it is worth noting', 'the simplest mental model is', 'game-changing', 'the fundamental insight', 'what you actually care about is', 'delve into', 'utilize']`
- `record_cap` = `8`
- `semantic_criteria` = `[{'instruction': 'Use familiar, precise language and natural sentences. Keep technical terms when they help the reader; avoid hype, canned signposting, needless qualifiers, invented labels, and decorative rhetoric.', 'key': 'plain_language'}, {'instruction': 'Lead with the useful point or requested action. Connect evidence, reasoning, and consequences in a readable order. Remove repeated conclusions, staged questions, and unprompted contrastive framing; retain real comparisons and genuine questions when useful.', 'key': 'direct_and_connected'}, {'instruction': 'Preserve source facts, numbers, links, citations, and uncertainty. Distinguish observed results from inference and untested claims. Do not invent evidence, deadlines, commitments, or a call to action.', 'key': 'facts_and_uncertainty'}, {'instruction': 'Use paragraphs, headings, lists, and ordinary punctuation when they clarify the content. Preserve natural contractions, relative clauses, first-person updates, and meaningful dates. Prefer varied rhythm; do not rewrite grammar or technical vocabulary merely to satisfy a pattern score.', 'key': 'natural_structure'}, {'instruction': 'Judge findings in context. Rewrite from the intended meaning when useful, preserving detail needed by the reader. A clean numeric score does not complete this semantic review.', 'key': 'revision'}, {'instruction': 'Write briefly, warmly, and directly in a natural personal voice. Use contractions and first-person updates when they fit. Avoid forced enthusiasm, ritual apologies, and unnecessary formality; keep enough detail to answer the actual request.', 'key': 'audience'}]`
