# Design

## Intent

A user who acts as CEO/CTO wants a product built by a small team of Claude
Code agents on their own Claude Code account. They talk only to a Product
Owner, ask for status reports or tell it to continue, and follow progress on
their issue tracker's board.

An earlier attempt wrapped Claude Code in a large custom control layer:
authority rules, a SQLite state store, evidence hashing, acceptance gates, a
fake Jira and a blocking pre-tool hook. It never delivered a single real
task. This design replaces it with native Claude Code features only, shipped
as a plugin so a project installs it and runs one setup wizard instead of
copying files and editing placeholders.

## Guiding ideas

- **One main loop does most of the work.** Procedures live in a skill that
  is loaded step by step. Subagents are used only where they earn it:
  parallel independent work, and verification by an agent that did not do
  the work. Split by context, not by org chart.
- **The finder is never the verifier.** Developer, Reviewer and QA are
  separate agents, and Reviewer and QA do not see the Developer's own
  account of the work. The PO's own tasks and decisions are checked by the
  Reviewer too.
- **Short entry point, steps on demand.** The `production-line` skill holds
  the flow and stop rules; each step (`resume`, `run-task`, `release`, ...)
  is a hidden skill the PO loads when it gets there.
- **Plugin files load as skills.** Everything an agent needs from the
  plugin (steps, tracker adapters, the stack table, init's templates) is a
  skill body loaded with the Skill tool, never a Read of a path under the
  plugin root: with `permissions.blockReadsOutsideWorkingDirectories` the
  Read tool refuses everything outside the project, and the plugin is
  installed outside it.
- **The tracker and git are the only state.** No ledger, no database. A new
  session reconciles the board with git and continues.

## Roles

| Role | How it runs | Responsibility |
|---|---|---|
| PO | main session (`agent` in the project's `.claude/settings.json`) | talks to the user, keeps the goal document, creates and orders tasks, runs the production line, merges and pushes, reports |
| Developer | subagent, own git worktree | implements one task on a feature branch, test first, fixes findings |
| Reviewer | subagent, read-only | fresh review of the diff (or plan) against the acceptance criteria; task review and decision review of the PO's work |
| QA | subagent | fresh verification: build, tests, runs on real samples, negative paths |
| Researcher | subagent, read-only | evidence on an external tool, library, service or approach; never decides, never a production stage |

The engineering manager is not a separate agent; it is a procedure inside
the PO. One fewer hand-off, and the workers stay directly visible in Claude
Code's agent view. Plugin agents are dispatched as `product-team:<name>`.

## PO oversight

The PO writes the tasks and criteria that Reviewer and QA judge against, so
it would otherwise be a single unchecked point. No new agent fixes this; the
Reviewer gets two more brief types:

- **Task review** before a task leaves `To Do`: criteria are checkable, the
  task serves the goal, a negative path exists, the risk call and likely
  files are right. Two failed rounds go to the user.
- **Decision review** before a decision is written into `DECISIONS.md`:
  `ACCEPT` or `OBJECT`; an objection goes to the user and dependent tasks
  wait.
- **Criteria concerns** in the Reviewer's and QA's hand-backs: the PO fixes
  the criteria or asks the user, never dismisses them. These rounds do not
  count as fix rounds.

The Researcher keeps research apart from decisions: it gathers evidence,
the PO decides, and the decision review checks the decision with the
Researcher's block in hand.

## Plugin vs project

The split follows reason-to-change. What the plugin author upgrades lives in
the plugin; what the project accumulates lives in the project.

**Plugin:** the five agents, the skills (`init`, `doctor`,
`production-line`, `team-rules`), the tracker adapters and these docs. The
plugin sets no settings: a plugin cannot set permissions, and a plugin's
own `agent` setting is deprecated (Claude Code 2.1.323), so the project
chooses its main agent.

**Project**, written by `init` and owned by the project afterwards:

- `AGENTS.md`: project facts in a marked block (name, chat language, default
  branch, product goal, tracker and its values, commands, QA output types),
  plus the `Specialists` and `Team rules` sections outside the block, which
  `init` never touches.
- `CLAUDE.md`: `@AGENTS.md` and the standing authorization.
- `.claude/settings.json`: allow and deny lists for the stack and tracker,
  `enabledPlugins`, and `extraKnownMarketplaces` pinned to the plugin's
  release tag `v<version>`.
- `docs/product/`: `GOAL.md` (written by the PO with the user),
  `DECISIONS.md`, `retros/`, and a custom tracker adapter when one is used.

Generic rules (one plain command per Bash call, five fix rounds and five
approaches, no parallel overlap, retro every 15, never fabricate expected
results) live in the plugin's `team-rules` skill, so they upgrade with the
plugin. The workers preload it; the PO invokes it as its first step, because
`skills:` preloading does not reach a main-thread agent.

**Main agent.** `init` writes `"agent": "product-team:po"` into the
project's `.claude/settings.json`, and `doctor` checks it. The plugin itself
sets no main agent, so installing it, at any scope, changes no session on
its own. If the PO is started in a repository without the `product-team`
block in `AGENTS.md` (by hand, or with `claude --agent`), it refuses to work
and only points to `/product-team:init`. See
[research/plugin-main-agent/report.md](research/plugin-main-agent/report.md).

The PO stays the session the user talks to; there is no CEO or CTO agent
above it. Every way of running the PO below another session costs it
something: as a subagent it loses `AskUserQuestion` and `Workflow`, as an
agent-team teammate its own subagents run in the foreground only, and as a
separate background session the session above can message it but not
approve its prompts. A status view is the `status-report` skill, not a
role. See
[research/main-session-po-or-cto/report.md](research/main-session-po-or-cto/report.md).

## Tracker adapters

Steps name tracker operations (`auth-check`, `list-open`, `read`,
`move`, `comment`, `create`, `edit`, `mark-blocked-by`, `close`, `setup`,
`protection-check`) instead of commands. Each adapter skill
(`tracker-github-gh`, `tracker-gitlab-glab`, `tracker-jira-twg`; the skill
for `Adapter: <name>` is `tracker-<name>`) gives
one literal single-line command per operation, plus the status mapping,
board order, blocked-by convention, key form, setup, allow rules and error
handling. The `tracker-adapter` skill is the contract.

- GitHub (`gh`) and GitLab (`glab`): plain `status:*` labels for the four
  middle statuses, no label for `To Do`, closed for `Done`.
- Jira (`twg`): six real statuses with any-to-any transitions, created by
  the user.
- Any other tracker: the PO writes an adapter from the CLI's `--help` into
  `docs/product/tracker.md` and uses it only after the user approves it.

Commands are written down, never improvised at run time, because an
unwritten command does not match the allowlist and a background worker
stalls on a prompt nobody sees.

## Setup and check

- **`/product-team:init`** checks preconditions (superpowers, `origin`,
  clean tree, default branch detected), detects the stack, proposes the
  tracker from the remote, asks the chat language and goal, shows the full
  change, and merges into existing files (only its own block, keeping the
  user's allow and deny rules). It commits locally and never pushes: the
  user pushes, then `init` runs `doctor`.
- **`/product-team:doctor`** is read-only and prints one `PASS`, `FAIL` or
  `PENDING` line per check with its fix, then `READY` or `NOT READY`: git,
  tracker, commands, allowlist coverage, plugins enabled, branch protection.
  Build and test commands still `pending` in a new repository are reported
  as pending, not failed.

## Specialists

Projects add their own checkers as normal project agents, listed in
`AGENTS.md` as `name — stage — when`. They run at `Review` or `QA` beside the
core worker, with the same blind brief and hand-back block; their failures
count toward the five fix rounds, and the task leaves the stage only when
all of them pass. See [specialists.md](specialists.md).

## Authorization

The user approves the setup once. `CLAUDE.md` records that this approval
covers committing on feature branches, merging into the default branch,
pushing it, the PO committing its own documents, and moving tracker
statuses. Force-push, history rewrites and deleting unmerged branches still
need the user. `.claude/settings.json` backs this with a deny list, which
also denies `Edit` and `Write` on the settings files, so agents cannot widen
their own permissions after `init`.

Releases stay a local `--no-ff` merge, a test run and a direct push of the
default branch. `doctor` fails when the default branch is protected against
that push; a pull-request release flow is out of scope.

Releases have two risk tiers. A task is high risk when its diff touches a
path on the project's `## Ask before release` list in `AGENTS.md`, or when
the Reviewer rates it high. A low-risk task releases on the standing
authorization. A high-risk task waits in `Waiting For Release` with a
`Question for the user:` comment until the user says yes, as in Anthropic's
risk tiers, where an agent's approval never counts as a person's. The
plugin's `PreToolUse` hook (`hooks/push_guard.py`) backs the path list: a
push to the default branch that changes a listed file, or the list itself,
becomes a permission prompt the PO cannot answer. It reads the list from
the pushed `AGENTS.md`, so shortening the list does not take effect in the
same push. A push from outside Claude Code is not seen; branch protection
would be the git-level lock, and it would end the direct push.

## Non-goals

- No custom control code, state database, evidence hashing or enforcement
  hooks, with one exception: the push guard (see "Authorization"). It is
  one small script with no state that turns a risky push into the user's
  permission prompt, because "ask the user first" written only in a prompt
  is not enough for the one step the user never reviews.
- No new core roles beyond PO, Developer, Reviewer, QA and Researcher;
  projects extend the team with specialists.
- Anti-goal: infrastructure progress reported as product progress. If the
  first real task does not reach `Done`, the setup failed.
