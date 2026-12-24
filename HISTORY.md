# Slop Sleuth history

[The complete pre-release history](https://github.com/mlgill/slop-sleuth-history-2026-12-24) retains the original commits, signatures, reviews and discussions. The [commit map](COMMIT_MAP.tsv) pairs each old hash with its replay, including branch tips. GitHub assigns new issue numbers and creation dates when copying records.

The import starts at [Slop Guard 5147c15](https://github.com/eric-tramel/slop-guard/commit/5147c155945e5b8b3cb03c9790462b56790b96aa), the common parent of the first writing rules. Eric W. Tramel and the [upstream contributors](https://github.com/eric-tramel/slop-guard/graphs/contributors) wrote the original code. The import removes an absolute development path from two MCP settings. The [August merge](https://github.com/mlgill/slop-sleuth-history-2026-12-24/commit/31f99f6) includes the two later upstream changes through [7ef2113](https://github.com/eric-tramel/slop-guard/commit/7ef2113c52f1b4765287f90ac0741b2051d66fcb). Their original commits remain upstream.

The replay keeps Michelle Gill’s 45 commits on main and two additional branch commits, with original author dates and recorded coauthors. It omits machine-specific container settings, shell histories and scratch files. The importer records the snapshot. GitHub’s contributor list alone cannot describe who wrote the project.

## Independent repository before release

| Archive | Subject | New record |
| --- | --- | --- |
| [Issue 1](https://github.com/mlgill/slop-sleuth-history-2026-12-24/issues/1) | Migrate the fork to Slop Sleuth and expose revision-bound annotations | [Issue 1](https://github.com/mlgill/slop-sleuth/issues/1) |
| [Issue 2](https://github.com/mlgill/slop-sleuth-history-2026-12-24/issues/2) | Replace inherited benchmark figures with measured Slop Sleuth results | [Issue 2](https://github.com/mlgill/slop-sleuth/issues/2) |
| [PR 3](https://github.com/mlgill/slop-sleuth-history-2026-12-24/pull/3) | Integrate the optional reader and measure how often editing warnings help | Archive only |
| [PR 4](https://github.com/mlgill/slop-sleuth-history-2026-12-24/pull/4) | Group reader findings by source block and explain each preset | Archive only |
| [Issue 5](https://github.com/mlgill/slop-sleuth-history-2026-12-24/issues/5) | Remove tracked devcontainer history, local gitconfig, and scratch files from HEAD and sdist | [Issue 3](https://github.com/mlgill/slop-sleuth/issues/3) |
| [PR 6](https://github.com/mlgill/slop-sleuth-history-2026-12-24/pull/6) | Remove tracked devcontainer artifacts and enforce sdist hygiene | Archive only |
| [PR 7](https://github.com/mlgill/slop-sleuth-history-2026-12-24/pull/7) | Show block metrics in the collapsed reader heading | Archive only |
| [PR 8](https://github.com/mlgill/slop-sleuth-history-2026-12-24/pull/8) | Hide empty web finding groups and show Document-wide first | Archive only |
| [PR 9](https://github.com/mlgill/slop-sleuth-history-2026-12-24/pull/9) | Use warm brown for Dark and keep Light near white in the web reader | Archive only |
| [Issue 10](https://github.com/mlgill/slop-sleuth-history-2026-12-24/issues/10) | Consider profile-specific OpenType proofreading fonts | [Issue 4](https://github.com/mlgill/slop-sleuth/issues/4) |

## Earlier fork

The original [public fork](https://github.com/mlgill/slop-sleuth-fork-archive) ended at [f6fc08e](https://github.com/mlgill/slop-sleuth-fork-archive/commit/f6fc08ec211485bbf07f49d6aba6a65b0bbd8867). Use this table for the older merge subjects.

| Original record | Subject | Copy |
| --- | --- | --- |
| [PR 1](https://github.com/mlgill/slop-sleuth-fork-archive/pull/1) | Add writing-quality rule pipeline with category-tagged violations | Archive only |
| [PR 2](https://github.com/mlgill/slop-sleuth-fork-archive/pull/2) | Add writing-quality rule pipeline with category-tagged violations | Archive only |
| [PR 3](https://github.com/mlgill/slop-sleuth-fork-archive/pull/3) | Document how to point uvx slop-guard at a fork or branch | Archive only |
| [PR 4](https://github.com/mlgill/slop-sleuth-fork-archive/pull/4) | Switch README MCP setup snippets to point at this fork | Archive only |
| [PR 5](https://github.com/mlgill/slop-sleuth-fork-archive/pull/5) | Make fork setup explicit and verify MCP transport | Archive only |
| [PR 6](https://github.com/mlgill/slop-sleuth-fork-archive/pull/6) | Add audience writing profiles and semantic review guidance | Archive only |
| [PR 7](https://github.com/mlgill/slop-sleuth-fork-archive/pull/7) | Report mixed batch input failures through the CLI exit code | Archive only |
| [PR 8](https://github.com/mlgill/slop-sleuth-fork-archive/pull/8) | docs: polish README with badges, pipeline diagram, and profile reference | Archive only |
| [PR 9](https://github.com/mlgill/slop-sleuth-fork-archive/pull/9) | ci: enable workflow_dispatch on CI and add status badge | Archive only |
| [Issue 10](https://github.com/mlgill/slop-sleuth-fork-archive/issues/10) | Migrate the fork to Slop Sleuth and expose revision-bound annotations | [Issue 1](https://github.com/mlgill/slop-sleuth/issues/1) |
| [PR 11](https://github.com/mlgill/slop-sleuth-fork-archive/pull/11) | Rename the fork to Slop Sleuth and add local annotations | Archive only |
| [Issue 12](https://github.com/mlgill/slop-sleuth-fork-archive/issues/12) | Replace inherited benchmark figures with measured Slop Sleuth results | [Issue 2](https://github.com/mlgill/slop-sleuth/issues/2) |
| [PR 13](https://github.com/mlgill/slop-sleuth-fork-archive/pull/13) | Replace inherited figures with measured Slop Sleuth benchmarks | Archive only |

Use `https://github.com/mlgill/slop-sleuth.git` for current development. The older `mlgill/slop-guard` URL redirects to the archive. Update saved remotes before pushing.
