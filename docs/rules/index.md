---
icon: lucide/list-checks
title: Rule library
description: Catalog of the rules that Slop Sleuth runs on every check.
---

# Rule library

Slop Sleuth ships a pipeline of small, independently scored rules. Each rule targets one formulaic pattern, flags the exact matching spans, and contributes a penalty toward the final score.

The library lists **39 rules** across four scopes — **24** in the default `ai_slop` pipeline, **14** in the opt-in `writing_quality` preset, and **1** additional rule for audience profiles. Select a rule to read the full rule page, including example violations, default thresholds, and a link to the source file.

## Word rules

Single-token checks. These are the cheapest rules and fire on individual AI-associated words.

- [Slop Word](slop-word.md)
- [Qualifier Word](qualifier-word.md)
- [Pretentious Word](pretentious-word.md)
- [Ecstatic Adjective](ecstatic-adjective.md)

## Sentence rules

One sentence at a time. Catches canned phrases, disclosures, tone markers, and templated pivots.

- [Slop Phrase](slop-phrase.md)
- [Tone Marker](tone-marker.md)
- [Weasel Phrase](weasel-phrase.md)
- [AI Disclosure](ai-disclosure.md)
- [Placeholder](placeholder.md)
- [Contrast Pair](contrast-pair.md)
- [Intrasentence Keyword Bold](intrasentence-keyword-bold.md)
- [Setup Resolution](setup-resolution.md)
- [Pithy Fragment](pithy-fragment.md)
- [Verbose Phrase](verbose-phrase.md)
- [Throat Clearing](throat-clearing.md)
- [Over Explanation](over-explanation.md)
- [Redundant Pair](redundant-pair.md)
- [Cliche Phrase](cliche-phrase.md)
- [Foreign Phrase](foreign-phrase.md)
- [Passive Voice](passive-voice.md)

## Paragraph rules

Adjacent-line structure. Catches bullet runs, blockquotes, horizontal rules, and listicle layouts.

- [Structural Pattern](structural-pattern.md)
- [Bullet Density](bullet-density.md)
- [Blockquote Density](blockquote-density.md)
- [Bold Term Bullet Run](bold-term-bullet-run.md)
- [Horizontal Rule Overuse](horizontal-rule-overuse.md)
- [Narrative Heading](narrative-heading.md)

## Passage rules

Whole-document signals. Catches rhythm, density, and repetition across the full text.

- [Rhythm](rhythm.md)
- [Em Dash Density](em-dash-density.md)
- [Colon Density](colon-density.md)
- [Phrase Reuse](phrase-reuse.md)
- [Copula Chain](copula-chain.md)
- [Extreme Sentence](extreme-sentence.md)
- [Closing Aphorism](closing-aphorism.md)
- [Paragraph Balance](paragraph-balance.md)
- [Paragraph CV](paragraph-cv.md)
- [Long Sentence](long-sentence.md)
- [Exclamation Density](exclamation-density.md)
- [Emoji In Prose](emoji-in-prose.md)
- [Substantial Prose Style](substantial-prose-style.md)
