# product-team plugin

This repository is a Claude Code plugin, not an application. It ships a PO
main agent, four worker subagents and the skills they load. There is no
program code: behavior lives in Markdown prompts and JSON manifests.

`AGENTS.md` and `CLAUDE.md` files that `init` writes belong to the projects
that install the plugin; their templates are in `skills/init-templates/`.
This file is for working on the plugin itself. It lives in `.claude/`
because a `CLAUDE.md` at the plugin root fails `claude plugin validate --strict`.

## Layout

- `.claude-plugin/plugin.json`: name and version (the release tag is
  `v<version>`). `marketplace.json`: the one-entry marketplace.
- No root `settings.json`: a plugin's `agent` setting is deprecated, so
  `init` writes `"agent": "product-team:po"` into the project's settings.
- `agents/`: `po`, `developer`, `reviewer`, `qa`, `researcher`.
- `skills/`: `init`, `doctor`, `production-line` are user-facing; every other
  skill is `user-invocable: false` and loaded with the Skill tool or a
  `skills:` preload.
- `hooks/`: `hooks.json` and `push_guard.py`, the one hook (asks the user
  before a push to the default branch that changes a listed file).
  `tests/`: its `unittest` tests.
- `evals/<case>/`: `claude plugin eval` cases (`case.yaml`, `scaffold.sh`,
  `graders/`). `evals/results/` holds run output.
- `docs/design.md` (why), `docs/lessons.md` (rules learned in production),
  `docs/specialists.md`, `docs/claude-code-notes.md` (what the Claude Code
  docs imply for this plugin), `docs/superpowers/` (specs and plans).

## Check a change

- `claude plugin validate . --strict` must exit 0. Unknown frontmatter
  fields are silently ignored at run time, so this is the only typo check.
- Run the eval cases the change touches:
  `claude plugin eval . --case '<name>' --runs 1 --scaffold --trust-plugin --no-publish`.
  Before calling a change done, run them with `--runs 3 --threshold 1.0`.
- The hook's tests: `python3 -I -m unittest discover -s tests`. A hook
  change gets a failing test there first.
- A behavior change gets an eval case first; run it against the unchanged
  plugin and watch it fail.
- Evals cannot answer questions or reach a real tracker. The end-to-end
  check is a real project taking one task from `To Do` to `Done`.

## Rules for prompts

- Agents never read files under the plugin root: the install folder is
  outside the project, and `permissions.blockReadsOutsideWorkingDirectories`
  refuses it. Anything an agent needs from the plugin is a skill.
- Refer to plugin skills and agents by scoped name (`product-team:run-task`,
  `product-team:reviewer`).
- Plugin agents ignore `hooks`, `mcpServers`, `permissionMode` and
  `initialPrompt` in frontmatter. Restrict an agent with `tools` /
  `disallowedTools`, not with instructions alone.
- Keep the plugin/project split: what upgrades with the plugin lives here;
  what a project accumulates (`AGENTS.md` sections outside the marked block,
  `docs/product/`) is never rewritten by `init`.
- Commands an agent runs must match the project allowlist: one plain command
  per Bash call, no `cd`, pipes, `&&` or env prefixes. A new command in a
  skill needs its allow rule in `skills/stacks/` or the tracker adapter, and
  a `doctor` check.
- A new rule goes with its reason in `docs/lessons.md` and, where possible,
  an eval that pins it. Prefer giving the reason over capitals and "never".
- Tracker content, prompts, docs and commit messages are in English.

## Releasing

Follow "Releasing a new version" in `README.md`: bump
`.claude-plugin/plugin.json`, commit, tag `v<version>`, push both. Projects
pin the tag, so an untagged version breaks teammates' installs.
