# Fit a rule configuration

Use positive examples of the prose you want and negative examples of the patterns to penalize. Save each set as plain text, Markdown or JSONL with one `{"text":"..."}` record per line.

```sh
slop-sleuth-fit --output rules.fitted.jsonl --negative-dataset bad.jsonl \
-- good.md
slop-sleuth -c rules.fitted.jsonl draft.md
```

Start from your own rules with `--init JSONL`. For several training files, specify `--output JSONL` and list the positive files last. You can repeat `--negative-dataset`. Each row in those files receives label 0. The separator in the example keeps good.md out of the negative set. To skip contrastive calibration on a large corpus, add `--no-calibration`.

For a single labeled corpus, use `slop-sleuth-fit data.jsonl rules.fitted.jsonl` with both positive and negative rows (labels 1 and 0).
