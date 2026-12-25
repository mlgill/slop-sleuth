---
icon: lucide/book-open-text
---

# Slop Sleuth docs

Slop Sleuth checks English prose locally with deterministic rules. It scores text from 0 to 100, marks phrases to review, and returns plain rewrite advice.

Open a draft in the [browser preview](https://github.com/mlgill/slop-sleuth#browser-preview) or [Marked on macOS](integrations.md#marked-on-macos). For a separate sidebar, see the [optional reader](reader.md).

## Hello world

From a folder containing a README.md file, try the command line with `uvx`.

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth README.md
```

This runs Slop Sleuth in a temporary environment and prints a one-line score. Add `-v` to see individual matches and rewrite advice.

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth.git slop-sleuth -v README.md
```

See [Get started](get-started.md) for installation and CLI presets, or [Agents](agents.md) for Codex and Claude Code setup.
