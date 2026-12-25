# Try Slop Sleuth in Marked

Use the disposable `build/marked/Trial.sleuth.md` in this checkout. Marked reads one Markdown file. The preprocessor scores the UTF-8 input, including any metadata it receives, then adds controls to the preview. Findings follow the nearest `#`-style heading. The font and the score use [different checks](BROWSER.md).

## Prepare the trial

Run this from the checkout root with its existing uv environment. It embeds the [licensed font](OFL.txt) in the stylesheet so the preview needs no font installation. The last line prints the command to paste into Marked.

```sh
mkdir -p build/marked
{
  printf '@font-face{font-family:"Slop Sleuth - Select";src:url("data:font/ttf;base64,'
  base64 -i experiments/font/SlopSleuthSelect.ttf | tr -d '\n'
  printf '") format("truetype")}\n'
  cat experiments/font/marked.css
} > build/marked/Sleuth.css
cp -n examples/library-workshop/before.md build/marked/Trial.sleuth.md
printf '/opt/homebrew/bin/uv run --offline --no-sync --directory "%s" python -m experiments.font.marked\n' "$PWD"
```

## Set up one [Conductor rule](https://markedapp.com/help/Custom_Processor)

1. Add an enabled **Preprocessor** called **Sleuth trial**. Require both **Filename** equals `Trial.sleuth.md` and **Manually enabled**.
2. Add **Run Command** with the printed command. Add **Insert CSS File** with `build/marked/Sleuth.css`. Paste [marked.js](marked.js) into **Insert JavaScript**.
3. Open the trial and choose **Preview → Enable Custom Rule → Sleuth trial**. Expect one panel with **All** and **Baseline**, 33/100, 324 words, 9 penalty points and 2.8 points per 100 words.

## Check a real save

Choose **File → [New View into Current File](https://markedapp.com/help/Opening_Files#multiview)**. Enable the trial in both views. Set the first to Default / Casual and the second to Quality / Leadership. Only the first should mark “unlock” and only the second should mark “in order to”.

| Edit in the trial file | Casual | Leadership |
| --- | ---: | ---: |
| Original | 42 | 23 |
| Replace “robust” with “sturdy” and save | 54 | 29 |
| Undo and save | 42 | 23 |

After each save, check that both previews show the current word, one panel each and their own choices. Disable the rule in just one view. The other should keep its panel. After undo, run `cmp examples/library-workshop/before.md build/marked/Trial.sleuth.md` to verify the source.

The update hook uses only the two radio choices held in memory. A full reload can reset them. The native refresh and view checks still need a live trial. Remove the trial rule afterward.
