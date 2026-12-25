# Live controls in Marked

Use one preview for inline marks, scores and findings. For linked jumps between a document and a score window, use the [paired viewer](../../README.md#marked-on-mac).

## Set up the preview

From the source directory, use a Python environment with Slop Sleuth installed. The following commands prepare a copy of the workshop draft and print the command and script path for Marked. Use a folder outside a Git checkout for the trial.

```sh
mkdir -p "$HOME/Slop Sleuth Preview/experiments"
cp -R experiments/font "$HOME/Slop Sleuth Preview/experiments/"
cp -n examples/library-workshop/before.md "$HOME/Slop Sleuth Preview/Workshop.sleuth.md"
printf 'cd "%s" && "%s" -B -m experiments.font.marked\n' "$HOME/Slop Sleuth Preview" "$PWD/.venv/bin/python"
printf '%s\n' "$HOME/Slop Sleuth Preview/experiments/font/marked.js"
```

These commands assume the interpreter is in `.venv/bin/python`. Use your installed environment’s absolute Python path if it lives elsewhere.

In [Marked Conductor](https://markedapp.com/help/Custom_Processor), add a **Preprocessor** named **Slop Sleuth**. Choose **Manually enabled**. Paste the first printed line into **Run Command**. Choose the second path with the **Insert JavaScript File** picker. Use a built-in Marked style. The processor embeds the review font and styling in the preview. You can skip Style Manager and Font Book. Install a standalone font only if you want to use it separately in another app.

Open the copy in Marked and choose **Preview → Enable Custom Rule → Slop Sleuth**. Select **Default**, **Quality** or **All** for underlines. The scoring profile controls the full engine independently. The panel reports the source word count. Marked’s footer can include generated preview content.

Hover over an underlined phrase to see its finding and penalty. Findings keeps the totals, paragraph summaries and any details that cannot be shown on the text. The penalty total comes from the scoring profile.

Findings start collapsed above five paragraphs. Open a group to inspect its findings. Each preview remembers your choices on ordinary saves. A full reload can reset them. Group choices follow the block type and number, so inserting a paragraph can shift them.

With **Casual** selected, the workshop scores 42/100. Replace “robust” with “sturdy” and save to see 54/100. Undo and save to return to 42/100.
