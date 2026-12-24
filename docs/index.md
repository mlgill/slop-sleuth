---
icon: lucide/book-open-text
---

# Slop Sleuth docs

Slop Sleuth checks English prose locally with deterministic rules. It scores text from 0 to 100, marks phrases to review, and returns plain rewrite advice.

Read the [browser guide](reader.md) or try the [Marked pair](integrations.md) on a Mac. The guides are included in the repository.

## Hello world

Run the CLI once with `uvx`.

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth@v0.1.0 slop-sleuth README.md
```

That command selects Slop Sleuth in a temporary environment, lints the file, and prints a compact score line. Add `-v` to inspect individual matches and rewrite guidance.

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth@v0.1.0 slop-sleuth -v README.md
```

Continue with [Get Started](get-started.md) for installation and local workflows, or jump to [Agents](agents.md) for Codex and Claude Code setup.
