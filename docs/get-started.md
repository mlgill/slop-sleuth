---
icon: lucide/rocket
---

# Get started

For an interactive preview, follow the [browser](../README.md#browser-preview) or [Marked](../README.md#marked-on-mac) setup. To try the command line without installing a tool, use `uvx`.

## Run once

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth README.md
```

That command selects `mlgill/slop-sleuth`, runs the linter, and exits without installing a long-lived tool. Install Slop Sleuth from Git. It has no PyPI release. Append `@<full-commit-sha>` to the Git URL to pin a revision.

## Install the CLI

For a fresh install, use a `uv` tool. For an existing installation, see [migration](#migrate-an-existing-installation).

```bash
uv tool install --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth
slop-sleuth README.md
```

Pin a full commit SHA when reproducibility matters.

```bash
uv tool install --from 'git+https://github.com/mlgill/slop-sleuth.git@<full-commit-sha>' slop-sleuth
```

For a desktop MCP client, `uv tool dir --bin` reports the directory containing the installed executable. Configure its absolute `slop-sleuth-mcp` path as the command. See [Agents](agents.md) for launch arguments and connection checks.

## Migrate an existing installation

The new distribution shares four deprecated commands with earlier installations. An existing `uv tool upgrade slop-guard` cannot switch distributions. On macOS or Linux, stage the new tool separately.

```sh
root="$HOME/.local/share/slop-sleuth/cli"
UV_TOOL_DIR="$root/tools" UV_TOOL_BIN_DIR="$root/bin" \
  uv tool install --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth
"$root/bin/slop-sleuth" --version
"$root/bin/slop-sleuth-mcp" --version
export PATH="$root/bin:$PATH"
```

This changes command selection in the current shell. Old absolute paths still
work. Update your MCP command to the new absolute `bin/slop-sleuth-mcp` path
and register it as `slop-sleuth`. Keep your preset and path arguments. Verify both [MCP tools](agents.md) before disabling the previous registration. To roll back,
restore the old command and open a fresh shell. On Windows, use separate
`UV_TOOL_DIR` and `UV_TOOL_BIN_DIR` environment variables and select the
new executable directory in your shell.

Replace `sg`, `sg-fit`, `sg-hook` and `slop-guard` with `slop-sleuth`, `slop-sleuth-fit`, `slop-sleuth-hook` and `slop-sleuth-mcp`, respectively. Change Python imports from `slop_guard` to `slop_sleuth`. The old names are deprecated. Existing JSONL rule paths still load.

## Gate prose in CI

Set a threshold to fail CI when prose falls below a score.

```bash
slop-sleuth -t 60 README.md docs/**/*.md
```

Add `-v` to inspect individual hits, or `-j` when you want JSON output for scripts.

## Pick a rule preset

Slop Sleuth has six presets. Three [audience profiles](writing-profiles.md) cover casual writing, professional email and leadership updates. The default (`ai_slop`) targets model-generated tells. Pass `--preset writing_quality` for opinionated style checks, or `--preset all` to run both pipelines together.

Run the default `ai_slop` preset.

```bash
slop-sleuth README.md
```

Run the `writing_quality` preset.

```bash
slop-sleuth --preset writing_quality README.md
```

Run both presets in one pass.

```bash
slop-sleuth --preset all README.md
```

When the active pipeline includes any non-default preset, each violation in the JSON output carries a `category` field set to the preset that registered the rule, and the result includes `category_counts` aggregating violations per category. The default-only `ai_slop` output omits both fields and matches the pre-preset release schema.

## Work from source

See [development and verification](development.md) and [fitting a rule configuration](fitting.md). For local documentation, run `make docs-serve` or `make docs-build`.
