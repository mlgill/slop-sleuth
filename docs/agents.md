---
icon: lucide/bot
---

# Agents

Connect Claude Code or Codex to the local Slop Sleuth MCP server over stdio. Both clients can select `mlgill/slop-sleuth` directly.

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth-mcp
```

The server runs locally over stdio with no API calls or model-side judging. It exposes two tools returning structured JSON with exact spans and rewrite advice: `check_slop` for text in memory and `check_slop_file` for a file on disk.

## Codex

Add this source-qualified command to `~/.codex/config.toml`.

```toml
[mcp_servers.slop-sleuth]
command = "uvx"
args = ["--from", "git+https://github.com/mlgill/slop-sleuth.git", "slop-sleuth-mcp"]
```

## Claude Code

Add this source-qualified command to `.mcp.json`.

```json
{
  "mcpServers": {
    "slop-sleuth": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/mlgill/slop-sleuth.git", "slop-sleuth-mcp"]
    }
  }
}
```

## Choose a rule preset

The MCP server accepts the same `--preset` flag as the CLI (`default`, `writing_quality`, `all`, or the three [writing profiles](writing-profiles.md): `casual`, `professional-email`, and `leadership-update`). Both tools also accept a per-call `profile` argument, so one server entry covers every preset.

Use `slop-sleuth-mcp --preset casual --require-absolute-paths` when a plugin launches the server from a different working directory, and pass absolute paths to `check_slop_file`. Assess any returned `review_requirements` before claiming a draft meets the chosen profile. Deterministic scoring does not run that review.

To expose a second dedicated entry instead of passing `profile` per call, add another server block with `"--preset", "writing_quality"` appended to `args` (for example, `[mcp_servers.slop-sleuth-writing-quality]` in `~/.codex/config.toml` or `"slop-sleuth-writing-quality"` in `.mcp.json`).

When the active pipeline includes any rule outside the default `ai_slop` category, each violation carries a `category` field (`"ai_slop"` or `"writing_quality"`) and `category_counts` aggregates violations per category. For the default preset, MCP serialization can return `null` for these optional fields while CLI output omits them.

## Pin a revision

When an automation or team workflow needs a fixed revision, append `@<full-commit-sha>` to the Git URL.

```bash
uvx --from 'git+https://github.com/mlgill/slop-sleuth.git@<full-commit-sha>' slop-sleuth-mcp
```

Keep the Git source in the command so a fresh setup selects the same project.

## Use an installed executable

Install Slop Sleuth with the command in [Get started](get-started.md#install-the-cli), then run `uv tool dir --bin`. Point the MCP command at the absolute `slop-sleuth-mcp` path in that directory, with no arguments for the default preset or `["--preset", "writing_quality"]` for `writing_quality`. Running the executable directly avoids invoking `uvx` on every connection.

After installing or upgrading, confirm `--help` lists `--preset`, reconnect the client, list its tools, and call both `check_slop` and `check_slop_file` on a prose sample to verify structured output. Server startup alone does not test the output schema.

The tracked `.mcp.json` and `.codex/config.toml` use the same server name for development. Check which command your client selects if you also registered it globally. Start the client from the repository root to run `uv run slop-sleuth-mcp` against the checkout. Neither file contains a machine-specific absolute path.
