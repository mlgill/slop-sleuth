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

Marked 3 uses the same checkout. Slop Sleuth embeds the font and styles, so you can skip Font Book, custom CSS and Pandoc.

Run `pwd` in the folder where you ran `uv sync --locked --no-dev`. Replace `/Users/you/slop-sleuth` in both examples below with the path it prints.

1. In Marked, choose **Marked → Settings → Processor → Custom Rules** to open [Conductor](https://markedapp.com/help/Custom_Processor).
2. Add a rule named **Slop Sleuth**. Select **Pre** (preprocessor) and check **Enabled**. Remove the default filename condition if present and keep only **Manually enabled**.
3. Click **+ Action** and choose **Run Command**. Keep the quotes around the Python path.

   ```sh
   "/Users/you/slop-sleuth/.venv/bin/python" -B -m slop_sleuth_reader.font.marked
   ```

   `uv sync --locked --no-dev` creates `.venv` and installs Slop Sleuth there. The command runs the installed Marked module with `.venv/bin/python`, which uv creates locally. The Python executable is outside version control.

4. Click **+ Action** again and choose **Insert JavaScript File**. Select `src/slop_sleuth_reader/font/marked.js` from the repository.

   ```text
   /Users/you/slop-sleuth/src/slop_sleuth_reader/font/marked.js
   ```

5. Open your draft in Marked and choose **Preview → Enable Custom Rule → Slop Sleuth**. Save in your editor to refresh the preview.

[See the completed Conductor rule with example paths](assets/marked-conductor.png).

[Try the workshop draft](marked.md).

## Python only

See [CLI commands](cli.md), [MCP setup](agents.md) and [fitting a custom configuration](fitting.md).
