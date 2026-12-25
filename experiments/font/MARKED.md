# Try Slop Sleuth in Marked

Use the disposable `build/marked/Trial.sleuth.md` in this checkout. Marked reads one Markdown file. The preprocessor scores the UTF-8 input, including any metadata it receives, then adds controls to the preview. Findings use the reader’s existing paragraph, heading, quote and table blocks; document-wide findings appear first, and clean blocks are omitted. The font and the score use [different checks](BROWSER.md).

## Prepare the trial

Install the experimental [licensed font](OFL.txt), `SlopSleuthSelect.ttf`, if it is not already installed. Use its installed family rather than embedding the font as base64 in Marked’s CSS, since Marked may count the encoded font as document text.

Run from the checkout root with its existing uv environment:

```sh
mkdir -p build/marked
cp experiments/font/marked.css build/marked/Sleuth.css
cp -n examples/library-workshop/before.md build/marked/Trial.sleuth.md
printf '/opt/homebrew/bin/uv run --offline --no-sync --directory "%s" python -m experiments.font.marked\n' "$PWD"
```

## Set up one [Conductor rule](https://markedapp.com/help/Custom_Processor)

1. Add an enabled **Preprocessor** called **Sleuth trial**. Require both **Filename** equals `Trial.sleuth.md` and **Manually enabled**.
2. Add **Run Command** with the printed command. Add **Insert CSS File** with `build/marked/Sleuth.css`. Choose [marked.js](marked.js) with the **Insert JavaScript File** file picker (the typed path may not persist).
3. Open the trial and choose **Preview → Enable Custom Rule → Sleuth trial**. Expect one panel with **All** and **Baseline**, 33/100, 324 words, 9 penalty points and 2.8 points per 100 words.

## Check a real save

Choose **File → [New View into Current File](https://markedapp.com/help/Opening_Files#multiview)**. Enable the trial in both views. Set the first to Default / Casual and the second to Quality / Leadership. Only the first should mark “unlock” and only the second should mark “in order to”.

| Edit in the trial file | Casual | Leadership |
| --- | ---: | ---: |
| Original | 42 | 23 |
| Replace “robust” with “sturdy” and save | 54 | 29 |
| Undo and save | 42 | 23 |

After each save, check that both previews show the current word, one panel each and their own choices. Disable the rule in just one view. The other should keep its panel. After undo, run `cmp examples/library-workshop/before.md build/marked/Trial.sleuth.md` to verify the source.

The update hook uses only the two radio choices held in memory. A full reload can reset them. Verified in Marked on macOS on December 24: independent Default/Casual and Quality/Leadership views both updated on save and undo with the chosen settings retained, and collapsed paragraph groups updated without duplicates. The source bytes were restored exactly. A full refresh can reset choices; cross-window jumps are not implemented in this experimental view. Marked’s own footer can count the generated report text, so use the source word count in the Sleuth panel. Remove the trial rule after testing.
