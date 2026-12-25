---
icon: lucide/rocket
---

# Get started

For an interactive preview, follow the [browser](https://github.com/mlgill/slop-sleuth#browser-preview) or [Marked](https://github.com/mlgill/slop-sleuth#marked-on-mac) setup. To try the command line without installing a tool, use `uvx`.

## Run once

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth README.md
```

That command selects `mlgill/slop-sleuth`, runs the linter, and exits without installing a long-lived tool. Install Slop Sleuth from Git. It has no PyPI release. Append `@<full-commit-sha>` to the Git URL to pin a revision.

## Install the CLI

For a fresh install, use a `uv` tool.

```bash
uv tool install --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth
slop-sleuth README.md
```

Pin a full commit SHA when reproducibility matters.

```bash
uv tool install --from 'git+https://github.com/mlgill/slop-sleuth.git@<full-commit-sha>' slop-sleuth
```

For a desktop MCP client, `uv tool dir --bin` reports the directory containing the installed executable. Configure its absolute `slop-sleuth-mcp` path as the command. See [Agents](agents.md) for launch arguments and connection checks.

## Gate prose in CI

The command exits with status 1 for scores below 60. The threshold does not change the score.

```bash
slop-sleuth --threshold 60 README.md docs/**/*.md
```

Add `-v` to inspect individual hits, or `-j` when you want JSON output for scripts.

## Pick a rule preset

Slop Sleuth has six presets. Three [audience profiles](writing-profiles.md) cover casual writing, professional email and leadership updates. The default targets model-generated tells. Pass `--preset writing_quality` for opinionated style checks, or `--preset all` to run both pipelines together.

Run the default preset.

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

When the active pipeline includes any non-default preset, each violation in the JSON output carries a `category` field set to the preset that registered the rule, and the result includes `category_counts` aggregating violations per category. The default-only `ai_slop` output omits both fields.

## Work from source

See [development and verification](development.md) and [fitting a rule configuration](fitting.md). For local documentation, run `make docs-serve` or `make docs-build`.
