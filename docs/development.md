# Development and verification

From a local checkout, run the tools directly via `uv run` (`uv run slop-sleuth README.md`, `uv run slop-sleuth-browser`, `uv run slop-sleuth-mcp`, `uv run slop-sleuth-fit --help`, `uv run slop-sleuth-hook --help`). The tracked `.mcp.json` and `.codex/config.toml` launch `uv run slop-sleuth-mcp` against the local checkout with no machine-specific paths.

After installing or upgrading the MCP server, verify `--help` lists `--preset`, reconnect your client, and call both `check_slop` and `check_slop_file` on a short sample to confirm structured output validation.

```bash
make sync          # Install project and dev dependencies with uv
make check         # Ruff format/lint, ty type check, pytest (80% coverage minimum, including branches)
make docs-check    # Build Zensical docs and lint README.md + docs/*.md at threshold 60
make verify-wheel  # Build sdist/wheel, verify packaged reader assets and sdist contents
```

CI runs `make check` across Python 3.11, 3.12, and 3.13, `make docs-check`, the installed reader tests in `viewer_tests` and `make verify-wheel` on every pull request.
