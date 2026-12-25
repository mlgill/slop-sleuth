# Fit a Python rule configuration

Fitting writes a JSONL file with custom penalties and thresholds. Load it with `slop-sleuth --config rules.fitted.jsonl draft.md`. The fonts and built-in browser and Marked profiles stay unchanged.

Use positive examples of the prose you want and negative examples of the patterns to penalize. Save each set as plain text, Markdown or JSONL with one `{"text":"..."}` record per line.

```sh
slop-sleuth-fit --output rules.fitted.jsonl --negative-dataset bad.jsonl \
-- good.md
slop-sleuth -c rules.fitted.jsonl draft.md
```

Start from your own rules with `--init JSONL`. For several training files, pass `--output JSONL` and list positive files last. Repeat `--negative-dataset` as needed. Every row in those files gets label 0. The `--` separator keeps `good.md` out of the negative set. Add `--no-calibration` to skip contrastive calibration on a large corpus.

For a single labeled corpus, use `slop-sleuth-fit data.jsonl rules.fitted.jsonl` with both positive and negative rows (labels 1 and 0).
