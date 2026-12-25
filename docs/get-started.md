# Get started

Choose the browser to edit Markdown directly or Marked on Mac to follow saves from your editor.

Use Python 3.11 or later and [uv](https://docs.astral.sh/uv/). Both previews share one checkout.

```sh
git clone https://github.com/mlgill/slop-sleuth.git
cd slop-sleuth
uv sync --locked --no-dev
```

## Browser preview

For the browser, install [Pandoc](https://pandoc.org/installing.html). Run the command below and open the local URL it prints.

```sh
uv run slop-sleuth-browser examples/library-workshop/before.md
```

Pass a UTF-8 Markdown file up to 100,000 bytes or omit the filename to try the examples. Choose Edit to change the source, then Save or ⌘S on Mac. The preview follows external saves and keeps unsaved edits if the file changes. You can read a draft even when the editor cannot safely replace it.

## Marked on Mac

Marked 3 uses the same checkout. It embeds the font and styles. You can skip Pandoc and Font Book.

1. In Marked, open **Marked → Settings → Processor → Custom Rules**. This opens [Conductor](https://markedapp.com/help/Custom_Processor).
2. Add a **Preprocessor** named Slop Sleuth and select **Manually enabled**.
3. Enter the following paths for a checkout at `/Users/you/slop-sleuth`. Replace that prefix in both places with the path shown by `pwd` in your checkout.

   **Run Command**

   ```sh
   "/Users/you/slop-sleuth/.venv/bin/python" -B -m slop_sleuth_reader.font.marked
   ```

   **Insert JavaScript File**

   ```text
   /Users/you/slop-sleuth/src/slop_sleuth_reader/font/marked.js
   ```

4. Open your draft in Marked and choose **Preview → Enable Custom Rule → Slop Sleuth**. Save in your editor to refresh the preview.

[Try the workshop draft](marked.md).

## Python only

See [CLI commands](cli.md), [MCP setup](agents.md) and [fitting a custom configuration](fitting.md).
