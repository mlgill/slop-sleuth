---
icon: lucide/bot
---

# Agents

Connect Claude Code or Codex to the local Slop Sleuth MCP server over stdio. Both clients can select `mlgill/slop-sleuth` directly.

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth@v0.1.0 slop-sleuth-mcp
```

That starts the local MCP server without any API calls or model-side judging. The tools return structured diagnostics that agents can use while they draft docs, release notes, or status updates.

The MCP surface is small on purpose. Agents can call `check_slop` when they already have text in memory, or `check_slop_file` when they need to inspect a file on disk. Both tools return structured JSON, so the client can point at exact spans and feed the advice back into the rewrite loop.

## Codex

Add this source-qualified command to `~/.codex/config.toml`.

```toml
[mcp_servers.slop-sleuth]
command = "uvx"
args = ["--from", "git+https://github.com/mlgill/slop-sleuth@v0.1.0", "slop-sleuth-mcp"]
```

## Claude Code

Add this source-qualified command to `.mcp.json`.

```json
{
  "mcpServers": {
    "slop-sleuth": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/mlgill/slop-sleuth@v0.1.0", "slop-sleuth-mcp"]
    }
  }
}
```

## Choose a rule preset

The MCP server reads the same `--preset` flag as the CLI. The default preset checks the original rules. Pass `--preset writing_quality` for the opinionated style checks, or `--preset all` to run both. Both tools also accept a per-call `profile` selector, so one server can expose all presets. Existing separate entries remain supported.

The [writing profiles](writing-profiles.md) add `casual`, `professional-email`, and `leadership-update`. Use `slop-sleuth-mcp --preset casual --require-absolute-paths` for a plugin whose server working directory may differ from the caller's workspace. Always send absolute paths to that server. Assess any returned `review_requirements` before claiming the draft meets the chosen profile. Deterministic scoring does not perform that review.

For Codex, add both entries to `~/.codex/config.toml`.

```toml
[mcp_servers.slop-sleuth]
command = "uvx"
args = ["--from", "git+https://github.com/mlgill/slop-sleuth@v0.1.0", "slop-sleuth-mcp"]

[mcp_servers.slop-sleuth-writing-quality]
command = "uvx"
args = ["--from", "git+https://github.com/mlgill/slop-sleuth@v0.1.0", "slop-sleuth-mcp", "--preset", "writing_quality"]
```

For Claude Code, add both entries to `.mcp.json`.

```json
{
  "mcpServers": {
    "slop-sleuth": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/mlgill/slop-sleuth@v0.1.0", "slop-sleuth-mcp"]
    },
    "slop-sleuth-writing-quality": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/mlgill/slop-sleuth@v0.1.0", "slop-sleuth-mcp", "--preset", "writing_quality"]
    }
  }
}
```

When the active pipeline includes any non-default preset, each violation the MCP tool returns carries a `category` field (`"ai_slop"` or `"writing_quality"`) and `category_counts` aggregates violations per category. For the default preset, MCP serialization can supply `null` for these optional fields. CLI output omits them.

## Pin a revision

When an automation or team workflow needs a fixed revision, replace `@v0.1.0` with a full commit SHA from Slop Sleuth.

```bash
uvx --from 'git+https://github.com/mlgill/slop-sleuth@<full-commit-sha>' slop-sleuth-mcp
```

Keep the Git source in the command so a fresh setup selects the same project.

GitHub Pages is disabled. Read Markdown in the repository’s `docs/` directory or build the documentation locally with `make docs-build`.

## Use an installed executable

Install Slop Sleuth with the command in [Get started](get-started.md#install-the-cli), then run `uv tool dir --bin`. Set the MCP command to the absolute `slop-sleuth-mcp` path in that directory. Pass no arguments for the default preset, or `["--preset", "writing_quality"]` for the writing-quality preset. This starts the executable directly, so a desktop client does not invoke `uvx` on every connection. Keep a working existing configuration unless you intend to change it.

After installation or an upgrade, confirm `--help` lists `--preset`, reconnect the client, list its tools, and call `check_slop` and `check_slop_file` with a prose sample. Verify successful structured results. Server startup alone does not test the output schema.

The tracked `.mcp.json` and `.codex/config.toml` use the same server name for development. Check which command your client selects if you also registered it globally. Start the client from the repository root to run `uv run slop-sleuth-mcp` against the checkout. Neither file contains a machine-specific absolute path.
