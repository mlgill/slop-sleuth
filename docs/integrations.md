# Optional integrations

Slop Sleuth includes two optional Marked workflows on macOS and an experimental local passage-signal adapter for the browser reader.

## Marked on macOS

The [base installation](get-started.md) includes the pair command. You need Marked 3 and Pandoc for Markdown. Plain text keeps its line breaks and literal punctuation. The scorer still applies its usual code exclusions. The pair runs locally without a browser, server or Marked processor rule.

```sh
slop-sleuth-pair --watch "My draft.md"
slop-sleuth-pair --profile professional-email "Letter.txt"
```

The first command watches saves with all rules. The second opens a snapshot. Use UTF-8 files you own up to 1 MiB, with no symlinks or hard links. On macOS use a physical path such as /private/tmp. Edit the original in your usual editor. The pair only reads it.

### Drop a file or choose one

Install Apple’s Command Line Tools and Pandoc, then run `slop-sleuth-pair --install-app`. This compiles a local app with an ad hoc signature. It has no Developer ID or notarization. Keep the Python environment and Pandoc in place. The app registers as an alternate viewer. It leaves your default editor alone.

Drop a single .md or .txt file on **Slop Sleuth Marked** in your home Applications folder, or double-click it to choose one. Stop watching before starting another session. To uninstall or rebuild, quit and move the app to Trash.

### Review a save

Drag Preview and Score side by side if needed. Choose a green mark in Score to jump to the yellow passage. Click the highlight to return to the first matching row. Overlaps share a mark. If the source location is uncertain, the row has no link.

![The second occurrence of a phrase marked M15](assets/marked-preview.jpg)

![Two findings share M15 in the score panel](assets/marked-score.jpg)

These cropped screenshots show the native prototype with a synthetic draft on macOS 27.2.1, Marked 3.2.48 (Setapp, Swiss style). The CLI passed the same two-window save and link checks with Pandoc 3.15. Other versions and sandboxed editions may handle external file links differently.

The watcher checks once a second and waits for two equal reads. Each save replaces two files in sequence. If the windows disagree, wait for both to refresh. Links use revision-specific targets. While a save is unreadable, the last good pair stays on screen. Relaunch if you move the file or either view stays stale. Code, embedded HTML and complicated markup may lack highlights. Remote images and web links are disabled. Some local images and links inside the draft folder remain active. Use trusted drafts and review Marked’s own processor and network settings.

### Stop and remove private copies

Click **Stop Watching** or press Control-C in Terminal. Closing Marked alone leaves the watcher running. Close the two Marked windows. Replace PAIR_ID with the 16 characters from the window titles or command output.

```sh
slop-sleuth-pair --clean PAIR_ID
```

Until cleanup, both copies contain private text under `~/Library/Application Support/Slop Sleuth Marked/Pairs/PAIR_ID/`. Keep the files together and unedited. Each launch creates a separate pair. Backups and Marked’s recent files can retain information after cleanup.

## Existing Marked preprocessor

Use Marked as a read-only proof sheet. Your usual editor owns the file.
The processor underlines findings in escaped Markdown source. Hover for
advice. The list includes findings without a precise location.

1. Install the [reader extra](reader.md). From the repository root, try the processor with a synthetic buffer and copy its absolute path.

   ```sh
   MARKED_PHASE=PROCESS MARKED_PATH=example.sleuth.md \
     .venv/bin/slop-sleuth-marked < examples/ferry.md
   printf '%s\n' "$PWD/.venv/bin/slop-sleuth-marked"
   ```

2. In Marked, open Settings → Processor → Custom Rules. Add a **Processor** rule with filename ending in `.sleuth.md`. Choose Run Command. Paste the absolute command path, quoting it if it contains spaces. Leave the default processor and other files alone.
3. Open a copy named `example.sleuth.md`. Toggle the processor for that document with ⌥⌘C. Save from your editor to refresh. Toggle again for ordinary rendering. Remove the rule to uninstall.

The command reads only stdin and returns HTML on stdout. It checks the suffix of
`MARKED_PATH` and requires `MARKED_PHASE=PROCESS`. Other requests return
`NOCUSTOM`. Marked may expand includes before sending its buffer. The proof
sheet refers to that buffer. It never opens the named file. No JavaScript,
update hook, custom stylesheet or extra permissions are necessary. The App
Store sandbox may prevent external commands. Use the browser reader if so.

See [Marked custom processors](https://marked2app.com/help/Custom_Processor.html)
and [custom styles](https://marked2app.com/help/Custom_Styles.html).

## Local passage experiment

**Credit to [EcoGPT](https://ecogpt.com) for [DualDet-v3-9B](https://huggingface.co/ecogpt/dualdet-v3-9b)**,
the teacher behind the [Slop Sans design](https://github.com/context-dot-dev/slopsans/blob/5773ac559bea48bc2d12abc88c2ef1474c092f9d/DESIGN.md).
Read the [attribution license](https://github.com/context-dot-dev/slopsans/blob/5773ac559bea48bc2d12abc88c2ef1474c092f9d/dist/EcoGPT-LICENSE.txt)
and retain applicable notices. Nobody named here endorses this reader.

The adapter accepts a user-supplied, authorized local JSON file compatible
with the [ss03 rank format](https://github.com/context-dot-dev/slopsans/blob/5773ac559bea48bc2d12abc88c2ef1474c092f9d/source/rank.json).
It reads a numeric `threshold` and a `weights` map from case-sensitive character
sequences of lengths one through six to finite numbers. Use regular files you own, without symlinks, up
to 1 MiB. Place the independently verified lowercase SHA-256 digest in
`rank.json.sha256` beside `rank.json`. A single line of shasum output with the digest first also works. The check detects changed bytes.
It cannot establish origin or rights.

```sh
slop-sleuth --viz --model /absolute/path/rank.json draft.md
```

No weights, models, fonts, scoring scripts, training or automatic downloads are
included. We could not establish a separate grant for Context's rank weights.
The EcoGPT terms cover its own model. The [font license](https://github.com/context-dot-dev/slopsans/blob/main/dist/OFL.txt)
and [MiniLM and ONNX notices](https://github.com/context-dot-dev/slopsans/blob/main/dist/ThirdPartyNotices.txt)
cover other artifacts. The combined classifier and neural bundle do not run here.

The first 160 whitespace-separated words include Markdown and code. The
adapter skips passages with fewer than 45 words containing ASCII letters.
Use English only. It converts digit runs to zero, limits punctuation, pads
the text and adds each matching character weight at each position. Larger
values point toward the model's machine-text class. The original objective
concerns provenance. It cannot establish authorship or predict which changes
will improve an email or technical report. A short sample, a different genre
or a code-heavy file can make the comparison misleading. No finding,
paragraph penalty, semantic review, lint score or exit status uses the value.
