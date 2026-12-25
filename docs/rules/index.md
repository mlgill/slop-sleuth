---
icon: lucide/list-checks
title: Rule library
description: Catalog of the rules that Slop Sleuth runs on every check.
---

# Rule library

Slop Sleuth ships a pipeline of small, independently scored rules. Each rule targets one formulaic pattern, flags the exact matching spans, and contributes a penalty toward the final score.

The library lists **39 rules** across four scopes — **24** in the default `ai_slop` pipeline and **14** in the opt-in `writing_quality` preset, and **1** additional rule for audience profiles. Open a card to read the full rule page, including example violations, default thresholds, and a link to the source file.

## Word rules

Single-token checks. These are the cheapest rules and fire on individual AI-associated words.

<div class="sleuth-rule-grid" markdown="1">
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Slop Word</span></span><span class="sleuth-rule-card__summary">Detect overused AI-associated slop words.</span>](./slop-word.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Qualifier Word</span></span><span class="sleuth-rule-card__summary">Detect weakening qualifier words and phrases.</span>](./qualifier-word.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Pretentious Word</span></span><span class="sleuth-rule-card__summary">Detect pretentious vocabulary with concrete plain-English replacements.</span>](./pretentious-word.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Ecstatic Adjective</span></span><span class="sleuth-rule-card__summary">Detect vague high-praise adjectives.</span>](./ecstatic-adjective.md)

</div>
</div>

## Sentence rules

One sentence at a time. Catches canned phrases, disclosures, tone markers, and templated pivots.

<div class="sleuth-rule-grid" markdown="1">
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Slop Phrase</span></span><span class="sleuth-rule-card__summary">Detect stock slop phrases and transition templates.</span>](./slop-phrase.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Tone Marker</span></span><span class="sleuth-rule-card__summary">Detect AI-style tone markers and opener tells.</span>](./tone-marker.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Weasel Phrase</span></span><span class="sleuth-rule-card__summary">Detect unattributed weasel phrases.</span>](./weasel-phrase.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">AI Disclosure</span></span><span class="sleuth-rule-card__summary">Detect direct AI self-disclosure statements.</span>](./ai-disclosure.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Placeholder</span></span><span class="sleuth-rule-card__summary">Detect unfinished placeholder markers.</span>](./placeholder.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Contrast Pair</span></span><span class="sleuth-rule-card__summary">Detect repeated contrast constructions that stage a binary opposition.</span>](./contrast-pair.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Intrasentence Keyword Bold</span></span><span class="sleuth-rule-card__summary">Detect short, mid-sentence keyword bold spans (LLM emphasis tic).</span>](./intrasentence-keyword-bold.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Setup Resolution</span></span><span class="sleuth-rule-card__summary">Detect setup-resolution rhetorical flips.</span>](./setup-resolution.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Pithy Fragment</span></span><span class="sleuth-rule-card__summary">Detect short evaluative pivot fragments.</span>](./pithy-fragment.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Verbose Phrase</span></span><span class="sleuth-rule-card__summary">Detect wordy phrases with shorter equivalents.</span>](./verbose-phrase.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Throat Clearing</span></span><span class="sleuth-rule-card__summary">Detect throat-clearing phrases that delay the actual point.</span>](./throat-clearing.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Over Explanation</span></span><span class="sleuth-rule-card__summary">Detect over-explanation phrases that announce the obvious.</span>](./over-explanation.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Redundant Pair</span></span><span class="sleuth-rule-card__summary">Detect redundant word pairs where one word implies the other.</span>](./redundant-pair.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Cliche Phrase</span></span><span class="sleuth-rule-card__summary">Detect worn metaphorical clichés.</span>](./cliche-phrase.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Foreign Phrase</span></span><span class="sleuth-rule-card__summary">Detect foreign and Latin phrases with plain-English equivalents.</span>](./foreign-phrase.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Passive Voice</span></span><span class="sleuth-rule-card__summary">Detect passive voice constructions with a two-tier confidence model.</span>](./passive-voice.md)

</div>
</div>

## Paragraph rules

Adjacent-line structure. Catches bullet runs, blockquotes, horizontal rules, and listicle layouts.

<div class="sleuth-rule-grid" markdown="1">
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Structural Pattern</span></span><span class="sleuth-rule-card__summary">Detect listicle-like structural patterns in paragraphs.</span>](./structural-pattern.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Bullet Density</span></span><span class="sleuth-rule-card__summary">Detect bullet-heavy document formatting.</span>](./bullet-density.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Blockquote Density</span></span><span class="sleuth-rule-card__summary">Detect excessive thesis-style blockquote usage.</span>](./blockquote-density.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Bold Term Bullet Run</span></span><span class="sleuth-rule-card__summary">Detect runs of bullets that start with bold terms.</span>](./bold-term-bullet-run.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Horizontal Rule Overuse</span></span><span class="sleuth-rule-card__summary">Detect overuse of horizontal rule separators.</span>](./horizontal-rule-overuse.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Narrative Heading</span></span><span class="sleuth-rule-card__summary">Detect narrative-poetic Markdown headings.</span>](./narrative-heading.md)

</div>
</div>

## Passage rules

Whole-document signals. Catches rhythm, density, and repetition across the full text.

<div class="sleuth-rule-grid" markdown="1">
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Rhythm</span></span><span class="sleuth-rule-card__summary">Detect monotonous sentence-length rhythm.</span>](./rhythm.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Em Dash Density</span></span><span class="sleuth-rule-card__summary">Detect overuse of em dashes across a passage.</span>](./em-dash-density.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Colon Density</span></span><span class="sleuth-rule-card__summary">Detect elaboration-colon overuse in prose passages.</span>](./colon-density.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Phrase Reuse</span></span><span class="sleuth-rule-card__summary">Detect repeated long n-gram phrase reuse.</span>](./phrase-reuse.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Copula Chain</span></span><span class="sleuth-rule-card__summary">Detect high copula-sentence density - an encyclopedic AI chain pattern.</span>](./copula-chain.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Extreme Sentence</span></span><span class="sleuth-rule-card__summary">Detect extremely long run-on sentences.</span>](./extreme-sentence.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Closing Aphorism</span></span><span class="sleuth-rule-card__summary">Detect moralizing or generalizing closing sentences.</span>](./closing-aphorism.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Paragraph Balance</span></span><span class="sleuth-rule-card__summary">Detect suspiciously uniform paragraph lengths.</span>](./paragraph-balance.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Paragraph CV</span></span><span class="sleuth-rule-card__summary">Detect suspiciously uniform paragraph lengths.</span>](./paragraph-cv.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Long Sentence</span></span><span class="sleuth-rule-card__summary">Detect moderately long sentences with a per-document cap.</span>](./long-sentence.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Exclamation Density</span></span><span class="sleuth-rule-card__summary">Detect excessive exclamation marks across a passage.</span>](./exclamation-density.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Emoji In Prose</span></span><span class="sleuth-rule-card__summary">Detect emoji embedded in prose.</span>](./emoji-in-prose.md)

</div>
<div class="sleuth-rule-card" markdown="span">

[<span class="sleuth-rule-card__head"><span class="sleuth-rule-card__title">Substantial Prose Style</span></span><span class="sleuth-rule-card__summary">Check substantial prose and request contextual review.</span>](./substantial-prose-style.md)

</div>
</div>
