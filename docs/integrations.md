# Optional integrations

## Marked on macOS

For marks and scores in one window, follow the [live preview setup](https://github.com/mlgill/slop-sleuth#marked-on-mac). Keep writing in your editor and save to refresh Marked. The preprocessor embeds the font, and the JavaScript file keeps your selections across saves.

The **Font marks** setting controls the red underlines, while **Scoring** controls the penalties. In the [workshop draft](https://github.com/mlgill/slop-sleuth/blob/main/examples/library-workshop/before.md), hover over “in order to” and switch from Baseline to Casual. The penalty drops from two points to one. These WebKit captures use Marked’s [Apex renderer](https://github.com/ApexMarkdown/apex) and built-in GitHub style.

![The same red underline with a two-point penalty under Baseline and a one-point penalty under Casual](assets/marked-penalties.png)

Open **Findings** for paragraph totals. A disclosure arrow appears when the paragraph has details to list. Document-wide findings stay in the list.

## Optional source proof sheet

For a read-only view of the Markdown source, use this separate processor.
The processor underlines findings in escaped Markdown source. Hover for
advice. The list includes findings without a precise location.

1. Install the [local reader](reader.md) environment. From the repository root, test the processor on a sample buffer and print its absolute path.

   ```sh
   MARKED_PHASE=PROCESS MARKED_PATH=example.sleuth.md \
     .reader/bin/slop-sleuth-marked < examples/ferry.md
   printf '%s\n' "$PWD/.reader/bin/slop-sleuth-marked"
   ```

2. In Marked, open Settings → Processor → Custom Rules. Add a **Processor** rule with filename ending in `.sleuth.md`. Choose Run Command. Paste the absolute command path, quoting it if it contains spaces. Leave the default processor and other files alone.
3. Open a copy named `example.sleuth.md`. Toggle the processor for that document with ⌥⌘C. Save from your editor to refresh. Toggle again for ordinary rendering. Remove the rule to uninstall.

The command reads only stdin and returns HTML on stdout. It checks the suffix of
`MARKED_PATH` and requires `MARKED_PHASE=PROCESS`. Other requests return
`NOCUSTOM`. Marked may expand includes before sending its buffer. The proof
sheet refers to that buffer. It never opens the named file. No JavaScript,
update hook, custom stylesheet or extra permissions are necessary. The App
Store sandbox may prevent external commands. Use the browser reader if so.

See [Marked custom processors](https://markedapp.com/help/Custom_Processor)
and [custom styles](https://marked2app.com/help/Custom_Styles.html).

## Local passage experiment

Pass a local JSON weights file with `--model`, using only data you have permission to use under its license. The adapter reads a numeric `threshold` and a `weights` map from case-sensitive 1–6 character sequences to finite numbers. Both the JSON file and its sidecar digest must be regular files you own (up to 1 MiB, with no symlinks or hard links). Put the lowercase SHA-256 digest in `rank.json.sha256` beside `rank.json`; a single line of `shasum` output with the digest first also works. The digest detects changed bytes; it does not establish origin or rights.

```sh
slop-sleuth --viz --model /absolute/path/rank.json draft.md
```

The adapter inspects the first 160 whitespace-separated words (including Markdown and code) and skips passages with fewer than 45 words containing ASCII letters. Use English only. It collapses digit runs to `0`, filters punctuation, pads the text, sums matching character weights at each position, and compares the total with `threshold`. This experimental signal stays separate from linting. No finding, paragraph penalty, semantic review, score, or exit status uses it, and it cannot establish authorship or tell you what to edit. Short drafts, genre shifts, or heavy code can skew the total.
