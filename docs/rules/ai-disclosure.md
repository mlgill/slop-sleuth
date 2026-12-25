# AI Disclosure

Detect direct AI self-disclosure statements.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/ai_disclosure.py)

## Flagged

- `"As an AI language model, I cannot browse the web."` Explicitly discloses model identity and capability limits.
- `"I am just an AI, so I do not have personal experience."` First-person model disclaimer breaks authorial voice.

## Not flagged

- `"The report uses only the provided dataset."` States scope directly without AI identity disclosure.
- `"I do not have evidence for that claim."` Epistemic limitation without model-specific boilerplate.

## Severity

High; disclosure phrases are strong and explicit AI-origin signals.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-10`
