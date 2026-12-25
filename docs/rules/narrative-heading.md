# Narrative Heading

Detect narrative-poetic Markdown headings.

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/paragraph/narrative_heading.py)

## Flagged

- `"## The Journey of Refactoring"`
- `"## The Art of Caching"`
- `"## The Power of Idempotence"`

## Not flagged

- `"## Caching strategy"`
- `"## How retries work"`
- `"## Refactor plan"`

## Severity

High per hit; the pattern is rare in authored prose.

## Default configuration

- `context_window_chars` = `60`
- `penalty` = `-4`
