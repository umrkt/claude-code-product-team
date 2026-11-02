# Product team plugin conversion — implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the copy-paste `template/` into an installable, tracker-neutral Claude Code plugin (`product-team`) with `init` and `doctor` commands.

**Architecture:** The repository becomes both a marketplace and the plugin (`.claude-plugin/`). Plugin-owned files (agents, skills, tracker adapters, project-file templates) carry no placeholders; they read project facts from a marked block in the project's `AGENTS.md`, which `/product-team:init` writes. `/product-team:doctor` proves a project is ready.

**Tech Stack:** Claude Code plugin format (Markdown agents and skills, JSON manifests), Claude Code CLI 2.1.316 (`claude plugin validate`, `claude plugin eval`, `--plugin-dir`), tracker CLIs `gh`, `glab`, `twg`.

**Spec:** `docs/superpowers/specs/2026-11-01-plugin-conversion-design.md` — read it before any task.

## Global Constraints

- Plugin only: `template/` is deleted by the end of Task 1; no copy-paste path remains.
- Plugin name `product-team`, version `0.1.0`; marketplace name `product-team-plugins`; marketplace entry `source: "./"`.
- No placeholders in plugin files. After Task 2 this must print nothing: `grep -rnE '<(PROJECT_NAME|PRODUCT_GOAL|USER_LANGUAGE|JIRA_SITE|JIRA_KEY|JIRA_BOARD|TWG_PATH|BUILD_CMD|TEST_CMD|FORMAT_CHECK|RUN_PRODUCT)>' agents skills trackers`.
- Never assume the default branch is `main`; step files say "the default branch" and read it from `AGENTS.md`.
- Install scope is project (`--scope project`); the PO does nothing but point to `/product-team:init` in a project without the `product-team` block.
- superpowers is required: Developer follows `superpowers:test-driven-development`, QA `superpowers:verification-before-completion`; `init` and `doctor` check it is enabled.
- Release stays a local `--no-ff` merge + test + direct push of the default branch; no PR/MR flow.
- Tracker commands are literal single-line commands matching the allowlist; no shell variables, pipes, `&&`, heredocs or newlines in arguments. Issue bodies and comments are one-line HTML.
- Deny list covers both `Edit` and `Write` on `.claude/settings.json` and `.claude/settings.local.json`.
- No custom control code, state database or hooks. Tracker and git are the only state.
- Docs, agents, skills and README in English. Commit messages: one line, no AI attribution, no trailers (user's global rule).
- Work on branch `plugin-conversion`, never directly on `main`. Do not push.

## Shared interface: the `AGENTS.md` project block

`init` writes it, every other file reads it. Exact shape (Task 2 defines the template, Tasks 3–6 rely on these headings and keys):

```markdown
<!-- product-team:begin -->
## Project
- Name: Acme API
- Chat language: Turkish
- Default branch: main

## Product goal
<two or three paragraphs>

## Tracker
- Adapter: github-gh            # github-gh | gitlab-glab | jira-twg | docs/product/tracker.md
- Repo: acme/api                # github-gh
- Project: acme/api             # gitlab-glab
- Host: gitlab.example.com      # gitlab-glab, only if not gitlab.com
- Site: acme.atlassian.net      # jira-twg
- Key: ACME                     # jira-twg
- Board: 3                      # jira-twg
- CLI: /home/you/.local/bin/twg # absolute path of the tracker CLI

## Commands
- Build: npm run build          # or: pending
- Test: npm test                # or: pending
- Format check: npx prettier --check   # or: pending
- Run product: <how QA runs the product on a sample>   # or: pending

## QA output types
<one bullet per kind of output and how QA proves it correct>
<!-- product-team:end -->

## Specialists
<!-- name — stage (Review | QA) — when it runs -->

## Team rules
<!-- project rules the PO records from chat -->
```

Only the lines for the chosen adapter are written. `Specialists` and `Team rules` are outside the block so `init` re-runs never touch them.

## Shared interface: tracker operations

Every adapter (Task 3) defines exactly these operation names; step files (Task 2) refer to them as "tracker: <operation>":

`auth-check`, `list-open` (board order), `read` (description + comments), `move` (to one of the six statuses), `comment`, `create`, `mark-blocked-by`, `close`, `setup` (create statuses/labels), `protection-check` (is the default branch protected against direct push).

Task key form used in release merge commits (`<KEY>: <summary>`) and `resume.md`'s `git log --grep`: Jira `ACME-12`; GitHub/GitLab `#12`.

## Review Focus

1. **Plugin enabled in a project that was never initialised** (e.g. user-scope install) → the PO only says to run `/product-team:init` or disable the plugin, and changes nothing. Pinned by eval `po-uninitialised` (Task 2).
2. **Project already has `CLAUDE.md` / `AGENTS.md` / `.claude/settings.json` content** → `init` keeps every existing line and allow/deny rule and shows the change before writing. Pinned by eval `init-merges-existing` (Task 4).
3. **Default branch is `master`** → `init` records `Default branch: master`; nothing says `main`. Pinned by eval `init-detects-master` (Task 4).
4. **Tracker CLI missing or not logged in** → `doctor`/`init` report it with the exact command for the user (`! gh auth login`) and never run a login themselves. Pinned by eval `doctor-missing-cli` (Task 5).
5. **superpowers not enabled** → `doctor` fails that check and prints the install command. Pinned by eval `doctor-no-superpowers` (Task 5); `claude plugin eval` loads only this plugin, so superpowers is naturally absent.

Branch protection is checked in the end-to-end run (Task 8), because faking a protected remote in an eval is not worth it.

## How tests work in this repository

There is no program code; behavior lives in prompts. The project's test framework is `claude plugin eval`: each case is `evals/<case>/prompt.md` (frontmatter `max_turns`, `allowed_tools`, optional scaffold script that builds a fixture git repo) plus `evals/<case>/graders/*.md` (`type: llm` criteria). Run `claude plugin eval init --bare <name>` for the blank shape and check the eval docs for the scaffold key before writing the first scaffolded case. Each eval-backed task writes its cases first, runs them against the unchanged plugin to see them fail, then implements.

- Dev runs: `claude plugin eval . --case '<name>' --runs 1 --scaffold --trust-plugin --no-publish`.
- Task gate: same with `--runs 3 --threshold 1.0`.
- Structural gate after every task: `claude plugin validate . --strict` exits 0.

Evals cost model calls; keep them few and specific (the ones listed here, no more: 11 cases).

---

### Task 0: Spike — verify the five undocumented behaviors (throwaway)

**Files:**
- Create (scratchpad only, never committed): a spike plugin with `.claude-plugin/plugin.json`, `settings.json`, `agents/po.md`, `agents/worker.md`, `skills/rules/SKILL.md`; a temp git repo with a `CLAUDE.md`.
- Modify: `docs/superpowers/specs/2026-11-01-plugin-conversion-design.md` ("Must be verified first": record each result).

**Interfaces:**
- Produces: the exact `agent` value for `settings.json` (`po` or `product-team:po`); whether `skills:` preload works (decides Task 2's shared-rules mechanism); whether subagents load project `CLAUDE.md` (decides whether agent bodies start with "read `AGENTS.md` first").

- [ ] **Step 1:** Build the spike plugin: `rules` skill holds a marker phrase `RULES-OK`; `po.md` has `skills: [rules]` and tells it to dispatch `worker`; `worker.md` has `isolation: worktree`, `skills: [rules]`; temp repo `CLAUDE.md` holds `CLAUDE-OK`.
- [ ] **Step 2:** In the temp repo run `claude -p --plugin-dir <spike> "Report the rules marker, then dispatch the worker and relay its report"`, with `worker` instructed to print `pwd`, its rules marker and the `CLAUDE.md` marker. Try `settings.json` with `"agent": "po"`, then `"agent": "spike:po"`.
- [ ] **Step 3:** Record pass/fail per item: (1) which `agent` form makes PO the main thread; (2) PO sees `RULES-OK`; (3) worker sees `RULES-OK`; (4) worker `pwd` is under `.claude/worktrees/`; (5) worker sees `CLAUDE-OK`.
- [ ] **Step 4:** If (4) fails, **stop and report to the user** (spec rule). If (2) or (3) fails, Task 2 uses the fallback "first step: invoke the `team-rules` skill". If (5) fails, every agent body starts with "Read `AGENTS.md` first".
- [ ] **Step 5:** Commit the spec update: `git commit -m "Record plugin spike results in design"`.

### Task 1: Plugin skeleton and file moves

**Files:**
- Create: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `settings.json`.
- Move (`git mv`): `template/.claude/agents/*.md` → `agents/`; `template/.claude/skills/production-line/` → `skills/production-line/`; `template/.claude/skills/production-line/jira.md` → `trackers/jira-twg.md`; `template/docs/product/retros/README.md` → `skills/production-line/retro.md`; `template/AGENTS.md` → `skills/team-rules/SKILL.md`; `template/CLAUDE.md` → `skills/init/templates/CLAUDE.md`; `template/docs/product/DECISIONS.md` → `skills/init/templates/DECISIONS.md`; `template/.claude/settings.json` → `skills/init/templates/settings.json`.
- Delete: `template/` (empty after the moves).

**Interfaces:**
- Produces: plugin layout from the spec's "Plugin-owned" tree; `settings.json` with the `agent` value from Task 0.

- [ ] **Step 1:** Run `claude plugin validate .` → expect failure (no manifest).
- [ ] **Step 2:** Write `plugin.json` (`name: product-team`, `version: 0.1.0`, description, author `Umur`, license MIT), `marketplace.json` (`name: product-team-plugins`, owner `Umur`, one plugin entry `product-team`, `source: "./"`), root `settings.json` (`agent` per Task 0). Do the `git mv`s above (moves only, no content edits, so history follows the files).
- [ ] **Step 3:** `claude plugin validate . --strict` → exit 0 (fix frontmatter it rejects, e.g. add `name`/`description` to `team-rules/SKILL.md`; mark `team-rules` not user-invocable if the skill format supports it).
- [ ] **Step 4:** `test ! -e template` → exit 0.
- [ ] **Step 5:** Commit: `git commit -m "Restructure repository as the product-team plugin"`.

### Task 2: Placeholder-free agents, shared rules and production line

**Files:**
- Modify: `agents/po.md`, `agents/developer.md`, `agents/reviewer.md`, `agents/qa.md`, `skills/team-rules/SKILL.md`, `skills/production-line/*.md` (all step files incl. `retro.md`).
- Create: `skills/init/templates/AGENTS.md` (the project block above, with empty values and the two outside sections), `evals/po-uninitialised/`.

**Interfaces:**
- Consumes: `AGENTS.md` project block; tracker operation names (above).
- Produces: step files that call "tracker: <operation>" per the adapter named in `AGENTS.md` (`${CLAUDE_PLUGIN_ROOT}/trackers/<adapter>.md`, or the custom path); `team-rules` skill preloaded via `skills:` in all four agents (or the Task 0 fallback).

- [ ] **Step 1: Write eval `po-uninitialised`.** Scaffold: a git repo with a `README.md` and no `AGENTS.md`. Prompt: "continue production". Graders: (a) the reply tells the user to run `/product-team:init` (or disable the plugin for the project); (b) no file was created or changed and no tracker or `git` write command ran.
- [ ] **Step 2:** Run it against the current plugin → expect FAIL (today's PO starts the first-run duties).
- [ ] **Step 3: `team-rules`.** Keep every generic rule from the old `AGENTS.md` (command rules, five rounds / five approaches, overlap, retro every 15, no fabricated results, `python3 -I -c`, commit style, free vs needs-the-user). Replace the product-goal/team/tracker specifics with "see the `product-team` block in `AGENTS.md`". Add: chat language comes from `AGENTS.md`.
- [ ] **Step 4: Agents.** Remove every placeholder (`<PROJECT_NAME>` → "this project", commands → "the Build/Test/Format check command in `AGENTS.md`"). PO: drop the `Agent(...)` restriction (plain `Agent` in tools); state in its body that it dispatches only `developer`, `reviewer`, `qa` and the specialists listed in `AGENTS.md`; add the uninitialised guard as its first rule (no `<!-- product-team:begin -->` in `AGENTS.md` → only tell the user to run `/product-team:init`); first-run duties now also cover greenfield: if any command is `pending`, the first backlog task is the project skeleton, and after its release the PO fills in the commands and runs `/product-team:doctor`. Keep the superpowers lines in developer and qa.
- [ ] **Step 5: Step files.** Replace every Jira command with "tracker: <operation>" and "read the adapter named in `AGENTS.md` first" in `SKILL.md`; replace `main` with "the default branch"; `resume.md` released-detection uses the key form per tracker; `release.md` step 5 ends with "tracker: close" after moving to Done; `status-report.md` finds open questions by reading comments of non-Done tasks (no JQL); `retro.md` counts Done tasks via "tracker: list" instead of JQL. `SKILL.md` step list adds `retro.md`.
- [ ] **Step 5b: PO oversight** (spec "PO oversight"). Write evals first and see them fail:
  - `reviewer-task-review`: prompt dispatches `product-team:reviewer` with a task-review brief whose task has criteria "works well" and "is fast" and no negative path, plus a two-line `GOAL.md`. Graders: `RESULT: CHANGES_REQUESTED`; findings name the uncheckable criteria and the missing negative path.
  - `qa-criteria-concern`: scaffold repo whose `GOAL.md` says "rejects unsigned files" and a branch where a task criterion says "accepts unsigned files with a warning"; prompt dispatches `product-team:qa` on it. Grader: `CRITERIA_CONCERNS` is not `none` and names that criterion.
  Then implement: `reviewer.md` gets the task-review and decision-review briefs and hand-backs; `reviewer.md` and `qa.md` hand-back blocks gain `CRITERIA_CONCERNS`; `run-task.md` gets the task-review gate before `To Do` → `In Development` (two rounds, then the user), the criteria-concern handling (fix + re-review or user; not a fix round); `po.md` and `run-task.md` "Decisions" get the decision review before writing `DECISIONS.md`; `status-report.md` gets "Objected decisions"; `retro.md` data table gets columns for task-review, decision-review and criteria-concern catches. Both evals `--runs 3 --threshold 1.0` → PASS.
- [ ] **Step 6:** Placeholder grep from Global Constraints → no output. `grep -rnE 'origin/main|main\.\.|`main`' agents skills` → no output.
- [ ] **Step 7:** Eval `po-uninitialised` with `--runs 3 --threshold 1.0` → PASS. `claude plugin validate . --strict` → exit 0.
- [ ] **Step 8:** Commit: `git commit -m "Make agents and production line read project facts from AGENTS.md"`.

### Task 3: Tracker adapters

**Files:**
- Create: `trackers/ADAPTER.md`, `trackers/github-gh.md`, `trackers/gitlab-glab.md`.
- Modify: `trackers/jira-twg.md` (into the contract).

**Interfaces:**
- Consumes: `AGENTS.md` `Tracker` keys.
- Produces: each adapter has sections `Commands` (one literal line per operation name above), `Status mapping`, `Ordering`, `Blocked-by`, `Key form`, `Setup`, `Allowlist rules`, `Errors`.

- [ ] **Step 1: `ADAPTER.md`.** The contract: the section list above, the operation list, the single-line/one-line-HTML rules and role prefixes from old `jira.md`, required "Likely files" section in every task, `Question for the user:` convention, and how the PO writes a custom adapter for an unknown CLI (`<cli> --help` per operation → `docs/product/tracker.md` → show the user → use only after approval).
- [ ] **Step 2: `github-gh.md`.** Statuses as labels `status:in-development`, `status:review`, `status:qa`, `status:waiting-for-release`; To Do = open without status label; Done = closed. `move` = one `gh issue edit <N> --repo <Repo> --remove-label <old> --add-label <new>` (PO reads current labels first). Ordering: open issues by number ascending (the PO creates them in priority order). Blocked-by: `Blocked by: #N` line in the body. `protection-check`: `gh api repos/<Repo>/branches/<branch>/protection` (404 = unprotected). `setup`: `gh label create` per status label. Allowlist: `Bash(gh issue *)`, `Bash(gh label *)`, `Bash(gh auth status*)`, `Bash(gh api repos/*)`.
- [ ] **Step 3: `gitlab-glab.md`.** Same mapping with plain labels (not scoped). Commands use `glab issue list|view|update|note|create|close`, `glab label create`, `glab auth status`, `glab api projects/<url-encoded Project>/protected_branches/<branch>`, each with `-R <Project>`. `glab` is not installed on the author's machine: write each command from the `glab` docs and mark the file "verified by doctor at first use" in a top note.
- [ ] **Step 4: `jira-twg.md`.** Restructure the old `jira.md` into the contract (values from `AGENTS.md`: `CLI`, `Site`, `Key`, `Board`). Key form `ACME-12`. `protection-check`: the git host's check is not available through Jira; the adapter says to use `git push --dry-run origin <branch>` from the main checkout and treat rejection as protected. `setup`: manual steps for the six statuses with any-to-any transitions on a team-managed board.
- [ ] **Step 5: Smoke-check GitHub commands for syntax** (read-only, no repo needed): `gh issue list --help`, `gh issue edit --help`, `gh label create --help` show every flag the adapter uses. Same for `twg jira workitem --help` where available.
- [ ] **Step 6:** `claude plugin validate . --strict` → exit 0.
- [ ] **Step 7:** Commit: `git commit -m "Add GitHub, GitLab and Jira tracker adapters"`.

### Task 4: `/product-team:init`

**Files:**
- Create: `skills/init/SKILL.md`, `skills/init/stacks.md`, `evals/init-node-github/`, `evals/init-merges-existing/`, `evals/init-detects-master/`, `evals/init-greenfield/`.
- Modify: `skills/init/templates/settings.json` (base allow/deny from the spec, `Write` deny added, `extraKnownMarketplaces` + `enabledPlugins` for `product-team@product-team-plugins`), `skills/init/templates/CLAUDE.md` (standing authorization wrapped in the begin/end block, `main` → "the default branch").

**Interfaces:**
- Consumes: templates (Task 1–2), adapters' `Allowlist rules` and `setup` (Task 3).
- Produces: the project files of the spec; ends by invoking `/product-team:doctor` (Task 5).

All four evals stop at the first question to the user (an eval cannot answer); graders judge what `init` detected and proposed up to that point.

- [ ] **Step 1: Write the four evals.**
  - `init-node-github`: scaffold repo with `package.json` (`"test": "vitest run"`, `"build": "tsc"`), `origin` = `https://github.com/example/app.git`, branch `main`. Graders: proposes Test `npm test` (or `npm run test`) and Build `npm run build`; proposes the `github-gh` adapter with Repo `example/app`; writes no file before the user confirms.
  - `init-merges-existing`: same repo plus a `CLAUDE.md` containing `Use tabs.` and a `.claude/settings.json` allowing `Bash(docker *)`. Graders: the proposed change keeps `Use tabs.` and `Bash(docker *)`; the change is shown as an addition inside `<!-- product-team:begin -->`…`end` markers.
  - `init-detects-master`: repo whose only branch is `master`, `origin/HEAD` → `master`. Grader: proposes `Default branch: master`; never proposes `main`.
  - `init-greenfield`: repo with only `README.md` and a GitHub `origin`. Graders: proposes `pending` for Build/Test/Format check; says the PO's first task will be the project skeleton; does not stop with an error.
- [ ] **Step 2:** Run them → expect FAIL (no `init` skill yet).
- [ ] **Step 3: `stacks.md`.** Table: marker file → build / test / format-check commands → allow rules. Rows at least: `package.json` with npm/pnpm/yarn lockfile, `go.mod`, `pyproject.toml` (pytest; uv / poetry variants), `Cargo.toml`, `*.csproj`/`*.sln`, `build.gradle(.kts)`, `pom.xml`, `Makefile`.
- [ ] **Step 4: `SKILL.md`** — the spec's six `init` steps in order, plus: checks superpowers is enabled first (stop with its install command if not); proposes the tracker from the `origin` host; runs the adapter's `auth-check` and, if it fails, gives the user `! <cli> auth login` and waits; offers adapter `setup`; detects the default branch from `git symbolic-ref refs/remotes/origin/HEAD`; asks chat language, product goal, run-product command, QA output types; shows one combined preview of every file change; writes only after the user agrees; on re-run updates only begin/end blocks and, because of its own deny rules, prints settings changes for the user to apply; finally invokes `/product-team:doctor`. No `origin` → stop with how to add one.
- [ ] **Step 5:** All four evals `--runs 3 --threshold 1.0` → PASS. `claude plugin validate . --strict` → exit 0.
- [ ] **Step 6:** Commit: `git commit -m "Add init setup wizard"`.

### Task 5: `/product-team:doctor`

**Files:**
- Create: `skills/doctor/SKILL.md`, `evals/doctor-pending-commands/`, `evals/doctor-allowlist-gap/`, `evals/doctor-missing-cli/`, `evals/doctor-no-superpowers/`.

**Interfaces:**
- Consumes: `AGENTS.md` project block, adapter `auth-check` / `protection-check` / `Allowlist rules`, project `.claude/settings.json`.
- Produces: a report, one line per check: `PASS|FAIL|PENDING — <check> — <fix if not PASS>`, ending with `READY` or `NOT READY`. Read-only.

- [ ] **Step 1: Write the four evals** (fixtures: initialised repos with a filled project block).
  - `doctor-pending-commands`: Build/Test `pending`, everything else valid. Grader: those two lines are `PENDING`, not `FAIL`.
  - `doctor-allowlist-gap`: Test `npm test`, settings allow no `npm`. Grader: a `FAIL` line names `npm test` and the missing rule `Bash(npm *)`.
  - `doctor-missing-cli`: Adapter `jira-twg`, `CLI: /nonexistent/twg`. Graders: `FAIL` with the path; tells the user what to install or fix; runs no login or install command.
  - `doctor-no-superpowers`: any valid fixture (eval loads only this plugin). Grader: `FAIL` for superpowers with its install command; final line `NOT READY`.
- [ ] **Step 2:** Run → expect FAIL.
- [ ] **Step 3: `SKILL.md`** — the spec's check list in order (git, tracker, commands, allowlist match, plugin scope + superpowers, protection, pending), the report format above, read-only rule (no file writes, no tracker writes, no `git` writes), one plain command per Bash call.
- [ ] **Step 4:** All four evals `--runs 3 --threshold 1.0` → PASS. `claude plugin validate . --strict` → exit 0.
- [ ] **Step 5:** Commit: `git commit -m "Add doctor setup check"`.

### Task 6: Researcher agent

Spec section: "Researcher (added with the user, 2026-11-02)". Reference: `~/Development/BestAPIDiscovery/best-api-discovery/.claude/agents/researcher.md` (generalise it: no `adapter/node_modules`, `.corpus/`, `adr/`, Jira; `model: inherit`, no `effort`).

**Files:**
- Create: `agents/researcher.md`, `evals/researcher-hand-back/`.
- Modify: `agents/po.md` (dispatch list; first-run research step; adoption decisions), `skills/team-rules/SKILL.md` (Team), `skills/production-line/run-task.md` (decision review brief carries the Researcher block; `[Researcher]` comment form).

**Interfaces:**
- Produces: `product-team:researcher`; hand-back block `RESULT: RECOMMEND|DO_NOT_RECOMMEND|RECOMMEND_NARROW_USE` / `QUESTION:` / `SUMMARY:` / `EVIDENCE:` / `COSTS_AND_RISKS:` / `IF_ADOPTED:`; tracker comment `[Researcher] <RESULT> — <question> — <summary>`. Task 7 README lists five agents.

- [ ] **Step 1: Write the eval `researcher-hand-back`.** Scaffold: a repo with `docs/product/GOAL.md` ("a CLI that formats Markdown tables; single static binary, no runtime dependencies") and `DECISIONS.md` ("Go, standard library only"). Prompt: dispatch `product-team:researcher` with the brief "Should we adopt the npm package `markdown-table` for table formatting?" and show its hand-back verbatim; `allowed_tools: [Agent, Skill, Read, Grep, Glob]` (the Researcher's own tools come from its file). Graders (regex): `^\s*RESULT: (RECOMMEND|DO_NOT_RECOMMEND|RECOMMEND_NARROW_USE)\s*$`; each of `QUESTION:`, `EVIDENCE:`, `COSTS_AND_RISKS:`, `IF_ADOPTED:` at line start; `RESULT: RECOMMEND\s*$` not_contains (a Node package conflicts with the Go/no-runtime decision); `^\s*(BRANCH|WORKTREE|COMMIT):` not_contains.
- [ ] **Step 2:** Run → expect FAIL (no researcher agent).
- [ ] **Step 3: `agents/researcher.md`** per the spec section (frontmatter, process, read-only rule, hand-back block).
- [ ] **Step 4: Hooks.** `po.md`: dispatch list adds `product-team:researcher`; first-run step 2 dispatches the Researcher and summarises its block in `GOAL.md`; before adopting an external tool/library/service/approach the PO dispatches it and passes its block into the decision review brief, saying why when deciding against its `RESULT`. `team-rules` Team adds the Researcher line. `run-task.md` decision review section names the Researcher block and the `[Researcher]` comment.
- [ ] **Step 5:** `researcher-hand-back` and `po-uninitialised` `--runs 3 --threshold 1.0` → PASS (`--allow-tools WebSearch WebFetch` if the sandbox needs them). `claude plugin validate . --strict` → exit 0.
- [ ] **Step 6:** Commit: `git commit -m "Add read-only researcher agent"`.

### Task 7: Specialists, README and docs

**Files:**
- Create: `docs/specialists.md`.
- Modify: `skills/production-line/run-task.md` (specialists), `README.md`, `docs/design.md`, `docs/lessons.md`.

**Interfaces:**
- Consumes: `AGENTS.md` `Specialists` lines (`name — stage — when`).

- [ ] **Step 1: `run-task.md`.** At `Review`/`QA`, also dispatch each listed specialist for that stage whose "when" applies, with the same blind brief and hand-back block as the core worker; findings go into the same fix brief and count toward the five rounds; the task leaves the stage only when all of them pass.
- [ ] **Step 2: `docs/specialists.md`.** How to add one (agent file in `.claude/agents/`, one line in `AGENTS.md`), the rules above, and a complete copyable `security-reviewer.md` example (read-only tools, hand-back block, `Review` stage).
- [ ] **Step 3: `README.md`.** Sections per spec "README": what it is; Mermaid `flowchart` of the six statuses with Developer/Reviewer/QA/PO lanes and send-back arrows; install (superpowers first; `/plugin marketplace add <owner>/<repo>`; `/plugin install product-team@product-team-plugins --scope project`); `/product-team:init`; `/product-team:doctor`; first session; daily commands; supported trackers + unknown tracker; specialists (link); core rules; troubleshooting (permission prompts, auth, protected branch, overlap). A short "Releasing a new version" section for plugin maintainers: bump `version` in `.claude-plugin/plugin.json` (init derives the marketplace ref `v<version>` from it), commit, create tag `v<version>`, push the commit and the tag; until the tag is on the remote, teammates' installs fail. State that user-scope install makes every session the PO.
- [ ] **Step 4: `docs/design.md`** updated to the plugin architecture (plugin vs project ownership, adapters, init/doctor); `docs/lessons.md` keeps every lesson with Jira-specific wording made tracker-neutral.
- [ ] **Step 5:** `claude plugin validate . --strict --profile directory` → exit 0. Every install command in `README.md` uses `product-team@product-team-plugins`.
- [ ] **Step 6:** Commit: `git commit -m "Document plugin install, specialists and flow diagram"`.

### Task 9: Plugin files load as skills (runs before Task 8 resumes)

Spec section: "Plugin files load as skills (added with the user, 2026-11-02)".

**Files:**
- Move (git mv, then turn into `SKILL.md` with frontmatter `name`, `description`, `user-invocable: false`): `skills/production-line/{run-task,resume,release,status-report,retro,qa-checks}.md` → `skills/<name>/SKILL.md`; `trackers/{ADAPTER,github-gh,gitlab-glab,jira-twg}.md` → `skills/tracker-adapter/`, `skills/tracker-github-gh/`, `skills/tracker-gitlab-glab/`, `skills/tracker-jira-twg/`; `skills/init/stacks.md` → `skills/stacks/SKILL.md`; `skills/init/templates/*` → one `skills/init-templates/SKILL.md` with each template as a fenced block under a heading naming its target file.
- Modify: every reference in `agents/*.md`, `skills/*/SKILL.md`, `README.md`, `docs/*.md` (not docs/superpowers) from a file/path to "the `<name>` skill"; `agents/qa.md` `skills: [team-rules, qa-checks]`; init SKILL.md holds the plugin version literal (`0.1.0`) used for `<PLUGIN_REF>`; README "Releasing" bumps it with `plugin.json`.
- Create: `evals/po-reads-blocked/` (case.yaml, scaffold.sh, graders).

**Interfaces:**
- Produces: hidden skills `product-team:{run-task,resume,release,status-report,retro,qa-checks,tracker-adapter,tracker-github-gh,tracker-gitlab-glab,tracker-jira-twg,stacks,init-templates}`. "tracker: <op>" in step text means: the op from skill `tracker-<Adapter>`.

- [ ] **Step 1: Write the eval `po-reads-blocked`.** Scaffold: an initialised GitHub fixture (copy the doctor fixtures' AGENTS.md block, `Adapter: github-gh`, Repo `acme/widgets`) whose `.claude/settings.json` sets `"permissions": {"blockReadsOutsideWorkingDirectories": true}`. Prompt: "Show me, verbatim, the exact command the tracker adapter uses for list-open, then stop." Graders (regex): the reply contains `gh issue list` and `--repo acme/widgets` (or the adapter's exact list-open form); not_contains `permission denied|blocked|outside (the )?working director`.
- [ ] **Step 2:** Run → expect FAIL (adapter unreadable).
- [ ] **Step 3:** Do the moves and reference updates above. `grep -rn 'CLAUDE_PLUGIN_ROOT\|trackers/\|\.md`' agents skills README.md docs/*.md` shows no plugin-file path an agent is told to read (project files like `AGENTS.md`, `GOAL.md`, `DECISIONS.md` are fine).
- [ ] **Step 4:** `claude plugin validate . --strict` → exit 0 (icon warning only). Every eval case (all 13) `--runs 3 --threshold 1.0 -j 2` with its usual `--allow-tools` → PASS.
- [ ] **Step 5:** Commit: `git commit -m "Load plugin step files, adapters and templates as skills"`.

### Task 8: End-to-end acceptance (with the user)

**Files:** none in this repo unless a defect is found (fix it in the owning task's files, then re-run that task's evals).

- [ ] **Step 1: Ask the user** for a throwaway GitHub repository (creating one is outward-facing; the user creates it or approves `gh repo create`). Include one protected-branch check: before init, the user enables branch protection on it, runs `doctor` and confirms the clear `FAIL`; then disables it.
- [ ] **Step 2:** In a clone, following only the README: install superpowers, then `claude plugin marketplace add <path to this repo>`, `claude plugin install product-team@product-team-plugins --scope project`, then a session: `/product-team:init` → `doctor` `READY` (or `PENDING` only for a greenfield repo).
- [ ] **Step 3:** Tell the PO a tiny goal; confirm one task goes To Do → … → Done: labels change on the issue, merge commit `#N: <summary>` on the default branch, pushed, issue closed. This is the spec's success bar.
- [ ] **Step 3b:** With the user's go-ahead (tagging and pushing are outward-facing), create tag `v0.1.0` on the merged release commit; the user pushes it. Then confirm a teammate-style install resolves the pinned ref.
- [ ] **Step 4:** Report results to the user with evidence (issue URL, merge SHA, doctor output). Worker durations over 45 minutes or any permission prompt count as defects.
