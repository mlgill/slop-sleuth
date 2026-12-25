# Slop Phrase

Detect stock slop phrases and transition templates.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/slop_phrase.py)

## Flagged

- `"It's worth noting that reliability matters."` Uses a canned setup phrase instead of stating the claim directly.
- `"If you want, I can adapt this into a checklist."` Uses assistant-menu phrasing that breaks authored prose voice.

## Not flagged

- `"Reliability matters because retries hide partial failures."` Direct assertion with rationale and no framing template.
- `"The next section covers deployment constraints."` Legitimate transition written in plain style.

## Severity

Medium; each hit is a strong indicator of templated writing style.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-3`
