---
icon: lucide/rocket
---

# Get started

For an interactive preview, follow the [browser](https://github.com/mlgill/slop-sleuth#browser-preview) or [Marked](https://github.com/mlgill/slop-sleuth#marked-on-mac) setup. To try the command line without installing a tool, use `uvx`.

## Run once

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth README.md
```

This runs the linter from Git without installing it permanently. Append `@<full-commit-sha>` to the URL to pin a revision.

## Install the CLI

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

```bash
slop-sleuth README.md                           # default (24 rules)
slop-sleuth --preset writing_quality README.md  # opinionated style (14 rules)
slop-sleuth --preset all README.md              # both pipelines (38 rules)
```

When the active pipeline includes any rule outside the default `ai_slop` category, each violation in the JSON output includes a `category` field (`"ai_slop"` or `"writing_quality"`), and the result includes `category_counts`. Default-only runs omit both fields.

## Work from source

See [development and verification](development.md) and [fitting a rule configuration](fitting.md). For local documentation, run `make docs-serve` or `make docs-build`.
