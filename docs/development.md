# Development and verification

From a local checkout, run the tools directly via `uv run` (`uv run slop-sleuth README.md`, `uv run slop-sleuth-mcp`, `uv run slop-sleuth-fit --help`, `uv run slop-sleuth-hook --help`). The tracked `.mcp.json` launches `uv run slop-sleuth-mcp` against the local checkout with no machine-specific paths.

After installing or upgrading the MCP server, verify `--help` lists `--preset`, reconnect your client, and call both `check_slop` and `check_slop_file` on a short sample to confirm structured output validation.

```bash
make sync          # Install project and dev dependencies with uv
make check         # Ruff format/lint, ty type check, pytest with at least 80% combined coverage with branches
make docs-check    # Build Zensical docs and lint README.md + docs/*.md at threshold 60
make verify-wheel  # Build sdist/wheel and verify slop_sleuth/py.typed is packaged
```

CI runs `make check` across Python 3.11, 3.12, and 3.13, `make docs-check`, and `make verify-wheel` on every pull request.
