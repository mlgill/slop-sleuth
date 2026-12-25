# Slop Sleuth reader

For inline font marks and scoring profiles, use the [single-document preview](https://github.com/mlgill/slop-sleuth#browser-preview). This guide covers the optional sidebar reader. Click an underline for advice, or choose a finding to jump back to the passage. A double line means several rules overlap. Click again to cycle through them. Expand a block to see its findings. Each finding selects its own range even where underlines overlap. Findings without a reliable location stay in the sidebar.

## Install from source

Use a fresh environment in a checkout of this repository. The base wheel includes the UI files. The `viz` extra installs orjson for encoding local responses. The CLI and MCP server load no reader code during ordinary linting. Playwright is only for development.

```sh
uv venv --python 3.13 .reader
uv pip install --python .reader/bin/python '.[viz]'
source .reader/bin/activate
slop-sleuth --viz --preset all examples/ferry.md
slop-sleuth --viz --watch draft.md
slop-sleuth --viz --watch --edit draft.md
```

Set `BROWSER` to a trusted browser if the tab does not open automatically, and keep the browser sandbox enabled. Reloading clears the session key and discards unsaved edits, so copy any work before reloading or closing the tab. Press Ctrl+C in the terminal to stop the server.

## Appearance

Choose **System**, **Light**, or **Dark** in the header (requires CSS `light-dark()` support). System follows OS appearance changes by default. The reader stores only that preference in `~/.config/slop-sleuth-viz/theme`, even from read-only sessions. If saving fails, the current tab still updates.

## Read the results

**Overall** shows the analyzer’s rule score for the whole draft. Higher is better. Raw penalty points add the magnitudes of all findings, including document-wide checks and findings without an exact location. The raw rate divides those points by the draft word count and multiplies by 100. Lower is better for both. The score uses the analyzer’s own weighting. The reader omits rates below 20 words because they vary too much in short passages.

Each colored summary shows the word count, penalty points and rate. Open it to see the findings. Document-wide findings come first. Only blocks with matches appear, in draft order. Clean blocks still count toward the numbering. Headings, paragraphs, lists, quotes and pipe tables each have their own numbering. Nested or ambiguous markup can group differently from a Markdown renderer. Each block counts penalties that start there. These display groups leave the analyzer’s original ranges and score intact.

The score dot follows the analyzer’s bands (green for clean, amber for light or moderate, red for heavy or saturated). Raw points use green for zero and amber for any penalty. The rate uses green for zero, amber below 10 and red from 10 points per 100 words. Gray indicates an unavailable value. Each dot has a text description.

When a profile has saved guidance, its summary appears below the profile name. Open **Full rubric** to read the criteria. Audience presets use the same guidance for every draft, even below the threshold for requesting human review. These prompts do not affect the score. The header shows the file name and whether the reader is watching, showing a snapshot or editing.

The reader checks the exact UTF-8 revision and slices by Unicode code point. Markdown, code and embedded HTML remain literal text. Backtick spans and paired HTML code and pre tags have exclusion ranges. Tilde fences can receive marks. See [optional integrations](integrations.md) for Marked and the optional passage signal.

## Keep edits local

- The reader binds to a random IPv4 loopback port. The browser opens a temporary owner-only HTML file so other accounts cannot see the key in process arguments. On Linux the file lives in a private, temporary directory directly under your home directory so browsers with an isolated /tmp can open it. The server removes this file on the first authenticated read or normal shutdown. The launch link carries a private key in its fragment. The page removes it from the address bar and keeps it in memory. Use a trusted browser and keep that link private. The app loads no external assets, sends no telemetry and writes no drafts to browser storage.
- Use macOS or Linux and a UTF-8 file you own, up to 1 MiB. Use a physical path without symbolic links or hard links. On macOS, pass the physical `/private/tmp` path because `/tmp` is a symbolic link. The companion needs POSIX file descriptors and locks. Windows users can run the core CLI independently.
- Watch checks the selected file once per second. It follows ordinary atomic editor replacements within the same directory. It never accepts paths from the page.
- Only `--edit` exposes Save. Use a directory you own without group or public write access. Files with mixed line endings stay read-only. Save preserves uniform LF, CRLF or CR, stages a replacement beside the original and retains basic permission bits. The Mac version copies ACLs and extended attributes using fcopyfile. Files with Mac flags, including Finder locks, stay read-only. Linux saves require matching SELinux labels. Other Linux extended attributes or POSIX ACLs keep the file read-only. Read-only previews need no attribute checks. Save stops if the staged file has different ownership, group or mode. Atomic replacement changes inode identity and may change creation time. The first line break in a single-line file uses LF.
- Save checks the disk revision again before atomic replacement. Concurrent companion saves take a directory lock. An unrelated editor can still write between the last check and replacement. Finish external edits before saving here. On conflict, copy your unsaved text before choosing Cancel. Reopen the merged draft in your editor.

## Verify

Install [Pandoc](https://pandoc.org/installing.html) first. The browser preview test requires it.

```sh
uv sync --locked --extra viz --group viewer-test
uv run --no-sync playwright install chromium --only-shell
uv run --no-sync pytest viewer_tests
```
