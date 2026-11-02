---
name: production-line
description: Use when the PO runs production on tracker tasks (resuming work, reviewing tasks, dispatching Developer/Reviewer/QA, moving statuses, merging and pushing), holds a retro, or gives the user a status report.
---

# Production line

The engineering-manager procedure the PO follows. The tracker and git are
the only state; never keep a separate record.

Project facts (default branch, tracker, commands) come from the
`product-team` block in `AGENTS.md`. "tracker: <operation>" below means: run
that operation exactly as the tracker adapter defines it.

## Skills to load

The steps and the built-in tracker adapters are hidden skills of this
plugin; load each with the Skill tool when you reach it (never look for
them as files):

- Tracker adapter: `Adapter: github-gh` in `AGENTS.md` → the
  `product-team:tracker-github-gh` skill (likewise
  `product-team:tracker-gitlab-glab`, `product-team:tracker-jira-twg`). The
  contract all adapters follow is the `product-team:tracker-adapter` skill.
  A custom adapter is a project file: `Adapter:` gives its path (e.g.
  `docs/product/tracker.md`); read that file.
- Steps: `product-team:resume`, `product-team:run-task`,
  `product-team:release`, `product-team:status-report`,
  `product-team:retro`.
- QA loads `product-team:qa-checks` itself (preloaded in the `qa` agent).

`developer`, `reviewer`, `qa` and `researcher` in these skills are
dispatched as `product-team:developer`, `product-team:reviewer`,
`product-team:qa` and `product-team:researcher`.

## Flow

| Status | Who works | Leaves when |
|---|---|---|
| To Do | reviewer (task review) | task review PASS and PO picks it → In Development |
| In Development | developer | DONE → Review; BLOCKED → stop and report |
| Review | reviewer + Review specialists | all PASS → QA; CHANGES_REQUESTED → In Development |
| QA | qa + QA specialists | all PASS → Waiting For Release; FAIL → In Development |
| Waiting For Release | PO | merged, tested and pushed → Done |
| Done | — | — |

The tracker must always show the real status; the user tracks work from the
board.

## Push what you write

Workers branch from `origin/<default branch>`. After writing anything in
`docs/product/` (`GOAL.md`, `DECISIONS.md`, retros) or `AGENTS.md` (commands,
`Team rules`), and before dispatching anything, run on the default branch,
one plain command per Bash call: `git add <file>`,
`git commit -m "<one line>"`, `git push origin <default branch>`.

## Stop rules

Stop and report to the user (in their language) only when:

- the queue is done: nothing more can be started and running work is
  finished or blocked,
- a problem resisted five distinct approaches,
- a task failed Review or QA after its fifth fix round,
- a usage or rate limit was hit (see below),
- a retro is due (see below), or
- a question blocks all remaining work.

Collect non-blocking questions and suggestions for the report. Write each
one as a tracker comment on the task it concerns, role prefix first
(`[PO] Question for the user: …`, as the `product-team:tracker-adapter` skill says), so it survives the
session.

## Retro

Every 15 tasks that reach `Done` since the last retro, start no new task.
Let running tasks finish, then prepare and hold the retro with the user as in
the `product-team:retro` skill. Check the count before picking each new task.

## Worker duration

Each completion notice shows the worker's duration. A worker that took over
45 minutes may have sat on a permission prompt the user did not see. Note
it in the next report with the worker and task, and look for the command
that needed approval (ask the user if unclear), so the rule or the brief
can be fixed.

## Usage or rate limit

Dispatch nothing new. Let running workers finish and handle their
hand-backs. Post a `State:` comment on every task that is not `To Do` or
`Done` (where it stands, branch, next step). Then tell the user.

## Steps — load the skill when you reach it

1. The tracker adapter named in `AGENTS.md` (`Adapter:`): for a built-in one
   the `product-team:tracker-<adapter>` skill, otherwise the project file
   at the path given there. Exact commands per operation and error
   handling. Load it first.
2. `product-team:resume` — start of every "continue": reconcile, then pick
   a batch.
3. `product-team:run-task` — task review, then Developer → Review → QA loop
   with status moves (QA applies `product-team:qa-checks`).
4. `product-team:release` — merge, test, push, Done, cleanup.
5. `product-team:status-report` — the report format.
6. `product-team:retro` — when a retro is due: data, questions, record.
