# Tone Marker

Detect AI-style tone markers and opener tells.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/tone_marker.py)

## Flagged

- `"Would you like me to provide a shorter version?"` Meta-conversation phrasing is an AI tell in authored prose.
- `"Certainly, this approach works in most environments."` Formulaic opener pattern used by assistant responses.

## Not flagged

- `"This approach works in most environments."` Same claim without assistant-style framing.
- `"The failure occurred after the second retry."` Neutral narration without scripted dramatic setup.

## Severity

Medium to high; often a strong signal of assistant-authored tone.

## Default configuration

- `context_window_chars` = `60`
- `sentence_opener_penalty` = `-2`
- `tone_penalty` = `-3`
