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

1. Install the [reader extra](reader.md). From the repository root, try the processor with a synthetic buffer and copy its absolute path.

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

Supply a local JSON file. Use only data you have permission to use and follow its license.
The adapter reads a numeric `threshold` and a `weights` map from case-sensitive character
sequences of lengths one through six to finite numbers. Use regular files you own, without symlinks, up
to 1 MiB. Place the independently verified lowercase SHA-256 digest in
`rank.json.sha256` beside `rank.json`. A single line of shasum output with the digest first also works. The check detects changed bytes.
It cannot establish origin or rights.

```sh
slop-sleuth --viz --model /absolute/path/rank.json draft.md
```

The first 160 whitespace-separated words include Markdown and code. The
adapter skips passages with fewer than 45 words containing ASCII letters.
Use English only. It converts digit runs to zero, limits punctuation, pads
the text and adds each matching character weight at each position. The sidebar compares that sum with the threshold in your file. It cannot establish authorship or predict which changes
will improve an email or technical report. A short sample, a different genre
or a code-heavy file can make the comparison misleading. No finding,
paragraph penalty, semantic review, lint score or exit status uses the value.
