# Intrasentence Keyword Bold

Detect short, mid-sentence keyword bold spans (LLM emphasis tic).

[Python source](https://github.com/mlgill/slop-sleuth/blob/main/src/slop_sleuth/rules/sentence/intrasentence_keyword_bold.py)

## Flagged

- `"We need to **carefully consider** all the options before deciding."` Mid-sentence bold span used as arbitrary keyword emphasis.
- `"The system must remain **highly available** during peak hours."` Two-word emphasis inserted into otherwise normal prose.

## Not flagged

- `"**Note:** make sure to back up your data first."` Bold acts as a labeled lead-in at the start of the line.
- `"## A section heading without inline emphasis"` Markdown heading line with no inline bold.
- `"The release shipped on schedule and the team celebrated."` Plain prose without any bold formatting.

## Severity

Low per instance, medium when repeated frequently in one passage.

## Default configuration

- `advice_min` = `3`
- `context_window_chars` = `60`
- `max_words` = `5`
- `penalty` = `-2`
- `record_cap` = `5`
