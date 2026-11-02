---
name: production-line
description: Use when the PO runs production on tracker tasks (resuming work, reviewing tasks, dispatching Developer/Reviewer/QA, moving statuses, merging and pushing), holds a retro, or gives the user a status report.
---

# Production line

The engineering-manager procedure the PO follows. The tracker and git are
the only state; never keep a separate record.

Project facts (default branch, tracker, commands) come from the
`product-team` block in `AGENTS.md`. "tracker: <operation>" below means: run
that operation exactly as the tracker adapter file defines it.

## Plugin files

These paths are resolved here; pass them on as written, because the step
files and workers cannot resolve them:

- QA checks: `${CLAUDE_PLUGIN_ROOT}/skills/production-line/qa-checks.md`
  (every QA brief names this path).
- Built-in tracker adapters: `${CLAUDE_PLUGIN_ROOT}/trackers/<adapter>.md`.

`developer`, `reviewer`, `qa` and `researcher` in these files are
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
(`[PO] Question for the user: …`, as `ADAPTER.md` says), so it survives the
session.

## Retro

Every 15 tasks that reach `Done` since the last retro, start no new task.
Let running tasks finish, then prepare and hold the retro with the user as in
`retro.md`. Check the count before picking each new task.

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

## Steps — read the file when you reach it

1. The tracker adapter named in `AGENTS.md` (`Adapter:`): for a built-in one
   the adapter path under "Plugin files", otherwise the path given there. Exact commands per operation and error handling. Read first.
2. `resume.md` — start of every "continue": reconcile, then pick a batch.
3. `run-task.md` — task review, then Developer → Review → QA loop with
   status moves; `qa-checks.md` — what QA must check.
4. `release.md` — merge, test, push, Done, cleanup.
5. `status-report.md` — the report format.
6. `retro.md` — when a retro is due: data, questions, record.
