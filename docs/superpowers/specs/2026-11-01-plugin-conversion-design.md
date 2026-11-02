# Product team as a Claude Code plugin — design

Date: 2026-11-01. Status: awaiting user approval.

## Intent

Today this repository is a copy-paste template: a `template/` folder with a
PO, three worker subagents, a `production-line` skill and rule files full of
`<PLACEHOLDER>`s, hard-wired to Jira through the `twg` CLI. It works (it came
out of a real project, see `docs/lessons.md`), but a stranger who finds it on
GitHub has to own Jira and `twg`, hand-edit a dozen placeholders (searching
for `<` also hits the HTML in `jira.md`), guess the permission allowlist for
their stack, and only finds out the setup is wrong when a background worker
silently waits on a permission prompt.

The goal is to turn it into a **generic, installable Claude Code plugin**
that serves as an example of Claude Code orchestration and comes with clear
installation instructions.

## Who it is for, and what success looks like

A developer who already uses Claude Code and builds a product alone or in a
small team. Their first session:

1. Installs superpowers (if not already) and this plugin, a few commands
   copied from the README.
2. Runs `/product-team:init`: it detects the stack, asks which issue manager
   they use, writes the project files and permissions, and finishes with
   `/product-team:doctor` reporting green.
3. Talks the product goal through with the PO.
4. By the end of the session one real task has gone Developer → Review → QA,
   is merged to `main`, and its issue is closed.

If step 4 does not happen, the plugin failed, however good the setup looks
(this anti-goal carries over from `docs/design.md`).

## Goals

- Plugin only. Delete `template/`; there is no copy-paste path any more.
- Works with **GitHub Issues (`gh`, the default)**, **GitLab issues
  (`glab`)** and **Jira (`twg`)** out of the box.
- Any other issue manager: the PO writes an adapter for it from that CLI's
  `--help`, and the user approves it before use.
- No placeholders in plugin files. Project facts are gathered by `init`,
  mostly by detection, and asked for only when detection cannot settle them.
- A `doctor` command proves the setup works before the first task.
- The permission allowlist is generated for the detected stack.
- A Mermaid flow diagram in the README (roles, six statuses, send-back loops).
- Extensible: users can add their own specialist agents (security reviewer,
  docs writer, designer...) through a documented mechanism with one example.

## Non-goals

- No specialist agents shipped in v1, only the mechanism and an example.
- No new statuses. Specialists plug into existing stages.
- No custom control code, state database or enforcement hooks (unchanged
  from `docs/design.md`). Jira/tracker and git remain the only state.
- No migration tooling for projects that copied the old template.

## Anti-goals

- Installing the plugin silently turns every Claude Code session on the
  machine into the PO. (See "Install scope" below.)
- Agents being able to widen their own permissions after `init`.
- Tracker commands the PO improvises at run time without a written adapter:
  they do not match the allowlist and workers stall on unseen prompts (the
  most expensive lesson in `docs/lessons.md`).

## Decisions made with the user

- Plugin only; remove `template/`.
- Issue manager is chosen at setup through **adapter files**, one per
  tracker, all exposing the same operations. GitHub default, GitLab and Jira
  supported; others via a PO-written adapter approved by the user.
- `init` + `doctor` replace manual placeholder editing.
- Stack detection generates the allowlist.
- README gets a Mermaid flow diagram.
- Specialist agents: mechanism plus example only.
- Target user and first-session success as described above.
- **Release stays a direct push** of a local `--no-ff` merge to the default
  branch. `doctor` detects branch protection on the default branch (GitHub
  / GitLab API via the tracker CLI) and fails with a clear explanation. A
  PR/MR release flow is out of scope for v1.
- **Empty / greenfield repositories are supported.** When no stack is
  detected, `init` records build, test and format commands as `pending` in
  `AGENTS.md`; `doctor` reports them as pending (not failed) and passes
  otherwise. The PO's first backlog task is then the project skeleton
  (stack chosen with the user, build and test commands working); when it is
  released, the PO fills in the commands and re-runs `doctor`, which must
  then be fully green. A missing `origin` remote is still a hard stop:
  `init` tells the user how to create one.
- **The superpowers plugin is a required dependency.** The README installs
  it first; `init` and `doctor` check it is enabled and stop with the
  install command if not. The Developer keeps following
  `superpowers:test-driven-development` and QA
  `superpowers:verification-before-completion`.

## Facts verified in the Claude Code docs (2026-11-01)

- A plugin may ship a root `settings.json`; only `agent` and
  `subagentStatusLine` take effect. So `"agent": "po"` can come from the
  plugin; **permissions cannot** and must be written into the project's
  `.claude/settings.json`.
- Plugin agents support `name`, `description`, `model`, `tools`,
  `disallowedTools`, `skills`, `isolation: worktree` and others; `hooks`,
  `mcpServers` and `permissionMode` are ignored.
- Plugin agents are namespaced `product-team:<name>`; skills are invoked as
  `/product-team:<skill>`. `${CLAUDE_PLUGIN_ROOT}` is substituted in plugin
  skill Markdown (not exported to Bash).
- A repository can be both marketplace and plugin
  (`.claude-plugin/marketplace.json` with `source: "./"` plus
  `.claude-plugin/plugin.json`). Marketplace names starting with `claude-`,
  `anthropic-` etc. are reserved.
- A project's `.claude/settings.json` may hold `extraKnownMarketplaces` and
  `enabledPlugins`, so teammates who clone the repo are offered the plugin
  (each still installs once).
- `claude plugin validate .` checks the plugin before publishing.

## Must be verified first (spike, before building on it)

These are undocumented; the plan's first step is a throwaway test plugin
that checks each one:

1. `Agent(developer, reviewer, qa)` in the PO's `tools` matches the
   namespaced plugin agents (or needs `Agent(product-team:developer, ...)`).
   Fallback: drop the restriction and state it in the PO's instructions.
2. The plugin `settings.json` `agent` value: bare `po` or `product-team:po`.
3. `skills:` frontmatter preloads a plugin skill into plugin subagents and
   into the main-thread PO. (The shared rules design below depends on it.)
   Fallback: each agent's body starts with "read the `team-rules` skill".
4. `isolation: worktree` works for a plugin subagent dispatched by a plugin
   main-thread agent.
5. Subagents still load the project's `CLAUDE.md`/`AGENTS.md`.
   Fallback: every agent body starts with "read `AGENTS.md` first".

If item 4 fails, stop and go back to the user before building further:
every fallback (self-managed `git worktree add`, copying agents into the
project) reshapes the flow or breaks "plugin only".

Item 1 is moot for the final design: the PO's `Agent(...)` restriction is
dropped regardless, because it would also block project specialists. The
allowed agents (the three workers plus listed specialists) are stated in the
PO's instructions instead.

### Spike results (2026-11-01, Claude Code 2.1.316)

Spike plugin `spike` (agents `po`, `worker` with `isolation: worktree` and
`skills: [rules]`; skill `rules`; root `settings.json`) loaded with
`claude -p --plugin-dir <spike> --permission-mode bypassPermissions` in a
temp git repo whose `CLAUDE.md` holds `CLAUDE-OK`.

1. `Agent(...)` restriction: NOT TESTED (moot, the restriction is dropped).
2. Plugin `settings.json` `agent`: PASS for both forms. `{"agent":"po"}` and
   `{"agent":"spike:po"}` each made PO the main thread (reply began with the
   PO's "AS-PO" line, system prompt "You are PO."; control run without
   `settings.json`: "No"). Decision: use bare `"agent": "po"` in
   `settings.json` (`product-team:po` would also work).
3. `skills:` preload: SPLIT.
   - Subagent (worker): PASS. Worker reported `RULES-OK` from the
     preloaded `spike:rules` skill without reading any file.
   - Main-thread PO: FAIL. With `agent: po` and `skills: [rules]`, PO answered
     "NONE ... `spike:rules` is listed as available, but I haven't loaded it".
   Decision: workers get the shared rules via `skills: [team-rules]`; the PO's
   body must start with "first step: invoke the `team-rules` skill" (the
   documented fallback, PO only).
4. `isolation: worktree` for a plugin subagent dispatched by a plugin
   main-thread agent: PASS. Worker `pwd` = `.../repo/.claude/worktrees/agent-af6d89481802b57e3`
   (three runs, always under `.claude/worktrees/`).
5. Subagents load project `CLAUDE.md`: PASS. Worker reported `CLAUDE-OK`
   "already in my context", no file read. Decision: no "read `AGENTS.md`
   first" line needed in agent bodies (only `CLAUDE.md` was tested, not
   `AGENTS.md`).

## Architecture

### Plugin-owned vs project-owned

The split follows reason-to-change: what the plugin author upgrades lives in
the plugin; what the project accumulates lives in the project.

**Plugin (upgrades with the plugin):**

```text
.claude-plugin/
  plugin.json                 name: product-team, version 0.1.0
  marketplace.json            one entry, source "./"
settings.json                 { "agent": "po" }  (form per spike item 2)
agents/
  po.md developer.md reviewer.md qa.md   (no placeholders)
skills/
  team-rules/SKILL.md         shared working agreement (was template/AGENTS.md rules)
  production-line/
    SKILL.md resume.md run-task.md qa-checks.md release.md
    status-report.md retro.md (was docs/product/retros/README.md)
  init/SKILL.md + stacks.md   setup wizard and known-stack table
  doctor/SKILL.md             read-only setup check
trackers/
  github-gh.md gitlab-glab.md jira-twg.md
  ADAPTER.md                  the contract every adapter fills in
docs/
  design.md lessons.md specialists.md
README.md LICENSE
```

**Project (written by `init`, then owned by the project):**

- `AGENTS.md`: project facts and project-specific team rules. Sections:
  product goal (short), chat language, tracker (built-in adapter name, or
  path to a custom adapter) and its values (repo / site, project key, board),
  build, test, format-check and run-product commands, QA output types,
  specialists. The PO keeps appending team rules the user states in chat
  ("chat is not state").
- `CLAUDE.md`: `@AGENTS.md` plus the standing authorization (unchanged text).
- `.claude/settings.json`: allow/deny lists for the stack and tracker,
  `defaultMode`, `extraKnownMarketplaces`, `enabledPlugins`.
- `docs/product/DECISIONS.md`, `docs/product/retros/` (results only).
- `docs/product/GOAL.md`: still written by the PO with the user on first run.
- A custom tracker adapter, when used: `docs/product/tracker.md`.

### Install scope

Because the plugin sets the main-session agent, enabling it at user scope
would make every project's session the PO. The README and `init` install at
**project scope** (`--scope project`), and `init` writes `enabledPlugins`
into the project settings. If the PO starts in a repository with no
`AGENTS.md` written by `init`, it does nothing except tell the user to run
`/product-team:init` (or to disable the plugin for that project).

### Tracker adapters

`trackers/ADAPTER.md` defines the contract. Each adapter is one Markdown
file with:

- **Commands:** one literal, single-line command per operation the step
  files use: list open tasks in order, read one (description + comments),
  move status, comment, create task, mark "blocked by", close. Same rules
  as today's `jira.md`: no shell variables, pipes or newlines in arguments,
  so they match the allowlist.
- **Status mapping** for the six statuses.
  - Jira: six real statuses, any-to-any transitions (setup note explains
    how to create them on a team-managed board).
  - GitHub and GitLab: labels `status:in-development`, `status:review`,
    `status:qa`, `status:waiting-for-release`; To Do = open with no status
    label; Done = closed. Plain labels, not GitLab scoped labels, because
    scoped labels are a paid GitLab feature (to confirm while building).
- **Ordering:** Jira rank; on GitHub/GitLab the builder picks a simple rule
  (e.g. a `priority:` label, then issue number) and documents it.
- **Blocked-by:** Jira links; on GitHub/GitLab a `Blocked by: #N` line in
  the issue description, read by the PO.
- **Auth check** command (`gh auth status`, `glab auth status`, twg
  equivalent). Login is always done by the user.
- **Setup:** what `init` may create (labels) and what the user must do by
  hand (Jira statuses).
- **Allowlist rules** the adapter needs.

Unchanged across trackers: the "Likely files" section in every task, role
prefixes on every comment (`[PO]`, `[Developer · fix 2/5]`...), the
`Question for the user:` comment convention, and git as the source of
truth for "released" (`<KEY>: <summary>` merge commits; on GitHub/GitLab
the key is `#<number>` or the builder's chosen equivalent).

**Unknown tracker:** the PO runs that CLI's `--help`, fills in
`ADAPTER.md`'s contract into `docs/product/tracker.md`, shows it to the
user, and uses it only after approval. `doctor` then checks it like a
built-in one.

### `/product-team:init`

Runs in the main session, interactively, in the user's chat language.

1. Preconditions: a git repository with an `origin` remote and a clean tree
   (offer `git init` guidance, do not run destructive steps).
2. Detect the stack from `stacks.md` (Node npm/pnpm/yarn, Go, Python
   pytest/uv/poetry, Rust, .NET, Java Gradle/Maven, Make). Propose build,
   test and format-check commands; ask only what detection cannot settle,
   including how QA runs the product on a sample.
3. Ask for the issue manager, proposing the one the `origin` remote points
   to (github.com → GitHub, a GitLab host → GitLab). Check the CLI exists
   and the auth check passes; if not, tell the user the exact command to run
   themselves (`! gh auth login`). Offer to create the status labels.
4. Ask chat language and a short product goal.
5. Write the project files above. Existing files are merged, never
   replaced: in `AGENTS.md` and `CLAUDE.md`, `init` owns only the block
   between `<!-- product-team:begin -->` and `<!-- product-team:end -->`
   (the PO recognises an initialised project by this block); in
   `.claude/settings.json` it adds its rules and keeps the user's. It shows
   the full change and asks before writing. On re-run it updates only its
   own blocks; it never touches `docs/product/` content it did not create.
   The default branch is detected (`origin/HEAD`) and stored in `AGENTS.md`;
   step files say "the default branch" instead of `main`.
   After writing, `init` commits its own files (one-line message) but never
   pushes: it asks the user to run `! git push` and waits (user, 2026-11-02).
6. Run `doctor`.

### `/product-team:doctor`

Read-only; reports each check as pass/fail with the fix:

- git: repository, `origin`, clean tree, on `main`, `main` = `origin/main`.
- Tracker: CLI found, auth passes, the six statuses / labels exist, the
  project or repo is reachable.
- Build and test commands run (format check runs on a no-op file set).
- Every command in the adapter and in `AGENTS.md` matches an allow rule in
  `.claude/settings.json` and no deny rule.
- The plugin is enabled at project scope; superpowers is enabled.
- The default branch is not protected against direct push.
- Build / test commands marked `pending` are reported as pending, not failed.

### Shared rules

The generic rules from today's `template/AGENTS.md` (one plain command per
Bash call, five fix rounds / five approaches, no parallel overlap, retro
every 15, never fabricate expected results, `python3 -I -c` for fixtures,
commit message style, free vs needs-the-user actions) move into the
plugin's `team-rules` skill, preloaded into all five agents. Placeholder
values (`<TEST_CMD>` etc.) in agent and step files become "the test
command in `AGENTS.md`" and similar.

### Specialists (extension mechanism)

The user adds a normal project agent in `.claude/agents/<name>.md` and one
line in the `AGENTS.md` "Specialists" section: name, stage (`Review` or
`QA`), and when it runs. Example:
`security-reviewer — Review, alongside the Reviewer — only when auth or network code changed.`

The PO treats a specialist like Reviewer/QA: blind hand-off brief, the same
hand-back block, its failures count toward the five fix rounds, and the
task leaves the stage only when the core worker and every applicable
specialist pass. `docs/specialists.md` explains this and contains a complete
example `security-reviewer.md` to copy (not shipped as an agent).

### PO oversight (added with the user, 2026-11-01)

The user raised that the PO is a single point of failure: its task
definitions, acceptance criteria, risk classification and own decisions are
never challenged, and Reviewer/QA judge code against criteria the PO wrote.
The rule "the agent that did the work never verifies it" now applies to the
PO too. No new agent: the Reviewer gets two more brief types.

1. **Task review.** Before a task leaves `To Do` (new, or its criteria
   changed), the PO dispatches the Reviewer with a task-review brief: the
   task text, `GOAL.md` and `DECISIONS.md`, never the PO's rationale
   (blind hand-off). The Reviewer checks: criteria are checkable; the task
   serves the goal; at least one negative path; the risky / not-risky call
   is right; "Likely files" are plausible. Tasks created together are
   reviewed in one brief. `CHANGES_REQUESTED` → the PO revises and
   resubmits; after **two** failed rounds the task goes to the user.
2. **Decision review.** Before the PO writes a product or architecture
   decision into `DECISIONS.md`, the Reviewer gets a decision-review brief
   (the decision, `GOAL.md`, previous decisions). `ACCEPT` → written.
   `OBJECT` → posted to the user as a `Question for the user:` comment;
   tasks that depend on it wait, other work continues. Developer
   `DECISIONS` lines are in scope only when the PO promotes them to
   `DECISIONS.md`.
3. **Criteria concerns.** The Reviewer and QA hand-back blocks gain
   `CRITERIA_CONCERNS: <criterion number and why, or "none">`. The PO may
   not dismiss one: it either fixes the criteria (tracker comment, then a
   new task review) or brings it to the user. These rounds do not count
   toward the five fix rounds.

Reviewer hand-backs for the new briefs: task review `RESULT:
PASS|CHANGES_REQUESTED` with `FINDINGS` per task; decision review `RESULT:
ACCEPT|OBJECT` with `FINDINGS`. The status report gains an "Objected
decisions" line; the retro data counts what each of the three checks
caught.

### Researcher (added with the user, 2026-11-02)

Taken from the reference project's `researcher` agent and made generic. It
keeps research apart from decisions: the Researcher gathers evidence, the
PO decides, and the Reviewer's decision review checks the decision.

- Fifth core agent, `agents/researcher.md` (`product-team:researcher`):
  tools `Read, Grep, Glob, Bash, WebSearch, WebFetch, Skill`;
  `skills: [team-rules]`; `model: inherit`. It is not a production stage
  and never moves a tracker status.
- **When the PO dispatches it:** (1) the first-run research step (open-source
  tools and alternatives for the goal); (2) before any decision to adopt an
  external tool, library, service or approach, whether that becomes a
  `DECISIONS.md` entry or a task that adds a dependency. The Developer's own
  choices inside a task are out of scope unless the PO promotes them.
- **Brief (blind):** the question, `docs/product/GOAL.md`,
  `docs/product/DECISIONS.md`, and the code paths it touches; never the PO's
  preferred answer.
- **Process:** read the goal, decisions and relevant code; research primary
  sources (repository, docs, release notes, license, issues), citing URLs;
  check claims locally where possible without changing anything; weigh
  overlap, the gap it closes, cost (size, runtime, license, maintenance),
  risks, and name a cheaper alternative if one exists.
- **Read-only:** Bash only for read commands; downloads only into the
  session scratchpad, each in its own empty directory, never run from
  there; never edit, build, commit, push or write to the tracker.
- **Hand-back block:**
  `RESULT: RECOMMEND|DO_NOT_RECOMMEND|RECOMMEND_NARROW_USE`, `QUESTION`,
  `SUMMARY`, `EVIDENCE` (each item with URL or path, marked
  verified/doc/inference), `COSTS_AND_RISKS`, `IF_ADOPTED`.
- **Where the result goes:** first-run research → summarised in `GOAL.md`
  with the evidence links; an adoption question tied to a task → a tracker
  comment `[Researcher] <RESULT> — <question> — <summary>`. The decision
  review brief carries the Researcher's block; if the PO decides against the
  `RESULT`, the decision says why.
- `team-rules` "Team" lists the Researcher. `init`'s allow rules already
  include `WebSearch` and `WebFetch`.

### Plugin files load as skills (added with the user, 2026-11-02)

Found in the end-to-end run: with the user setting
`permissions.blockReadsOutsideWorkingDirectories: true`, the Read tool
refuses every file under the plugin root (it is outside the project, at
`~/.claude/plugins/cache/.../<version>/` or the marketplace source folder),
so the PO could not read adapters or step files. Skill bodies still load
through the Skill tool. The user chose: no manual step for anyone, so every
plugin file an agent needs is a skill body, never a Read of
`${CLAUDE_PLUGIN_ROOT}/...`.

- Production-line step files become hidden skills (`user-invocable:
  false`): `product-team:run-task`, `resume`, `release`, `status-report`,
  `retro`, `qa-checks`. `production-line` stays the entry skill and names
  them.
- Tracker adapters become hidden skills `product-team:tracker-github-gh`,
  `tracker-gitlab-glab`, `tracker-jira-twg`, and the contract
  `tracker-adapter`. `AGENTS.md` keeps `Adapter: github-gh`; the skill name
  is `tracker-<adapter>`. A custom adapter for another tracker stays a file
  in the project (readable).
- `stacks.md` becomes hidden skill `product-team:stacks`; init's templates
  become hidden skill `product-team:init-templates`.
- The plugin version that init writes as the marketplace ref comes from
  `claude plugin list --json` (the installed `product-team@...` entry), so
  `plugin.json` stays the single source; if unavailable, init asks the user.
- Subagents get the skills they need by `skills:` preload (verified for
  subagents in the spike) — QA preloads `qa-checks`.
- No agent or skill text tells anyone to Read a plugin path; nothing uses
  `${CLAUDE_PLUGIN_ROOT}`.

### Permissions written by `init`

Allow: `git`, the stack's tools, the tracker CLI, `python3`, `WebFetch`,
`WebSearch`, edits inside `.claude/worktrees/**`. Deny: today's list
(force push, `branch -D`, `git clean`, `sudo`, global git config, ...) plus
**both `Edit` and `Write`** on `.claude/settings.json` and
`.claude/settings.local.json` (today only `Edit` is denied). On re-run,
`init` cannot edit settings past its own deny rules; it prints the change
and the user applies it.

### README

Rewritten around the plugin: what it is, the Mermaid diagram, install
(superpowers first, then `/plugin marketplace add <owner>/<repo>`, `/plugin install
product-team@<marketplace> --scope project`), `init`, `doctor`, first
session, daily commands ("continue production", "give me a status report"),
supported trackers and how an unknown one is added, specialists, core
rules, troubleshooting (permission prompts, auth, overlap). Written in
English, like the rest of the repository.

### Existing docs

`docs/design.md` is updated to the plugin architecture; `docs/lessons.md`
keeps every lesson, with Jira-specific wording made tracker-neutral.

## Calls I made (for the user to check)

- `AGENTS.md` stays project-owned; generic rules move to a plugin
  `team-rules` skill so they upgrade with the plugin.
- Project-scope install; the PO refuses to work before `init`.
- `init` proposes the tracker from the git remote.
- Plain `status:*` labels on GitHub and GitLab; Done = closed issue.
- Deny `Write` as well as `Edit` on settings files.
- Specialists run at existing stages and count toward the five fix rounds.
- Marketplace name must avoid the reserved `claude-` prefix; I propose
  marketplace `product-team-plugins`, plugin `product-team`, version 0.1.0.
- Docs and README in English; chat language comes from `init`.
- Drop the PO's `Agent(...)` tool restriction (it would block specialists).
- `init` merges into existing files through a marked block; existing
  allow/deny rules are kept.
- The default branch is detected, not assumed to be `main`.
- Spike fallbacks as listed; a failing worktree spike stops the work.

## Left to the builder

- Exact wording of agents, skills and adapters.
- Task ordering rule on GitHub/GitLab.
- Contents of `stacks.md` beyond the listed stacks.
- How to verify (at minimum `claude plugin validate .` and one end-to-end
  run on a small sample repository with GitHub Issues that meets the
  first-session success bar).
