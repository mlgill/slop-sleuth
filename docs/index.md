---
icon: lucide/book-open-text
---

# Slop Sleuth docs

Slop Sleuth is a rule-based prose linter for formulaic writing. It scores text from 0 to 100, points to the exact spans that pulled the score down, and returns direct advice for the rewrite.

Read the [browser guide](reader.md) or try the [Marked pair](integrations.md) on a Mac. The guides are included in the repository.

## Hello world

Run the CLI once with `uvx`:

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth@v0.1.0 sg README.md
```

That command selects Slop Sleuth in a temporary environment, lints the file, and prints a compact score line. When you need the exact matches and rewrite guidance, rerun it with `-v`:

```bash
uvx --from git+https://github.com/mlgill/slop-sleuth@v0.1.0 sg -v README.md
```

Continue with [Get Started](get-started.md) for installation and local workflows, or jump to [Agents](agents.md) for Codex and Claude Code setup.
