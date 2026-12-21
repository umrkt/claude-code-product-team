---
name: run-task
description: 'Use when the PO runs one tracker task through the production line: task review, Developer, Review and QA dispatches, status moves, fix rounds and decision review.'
user-invocable: false
---

# Run one task

Each worker ends with a hand-back block (`RESULT`, `BRANCH`, `WORKTREE`,
`COMMIT`, `SUMMARY`, `FINDINGS`, `UNVERIFIED`; the Developer also `DECISIONS`, Reviewer
and QA also `CRITERIA_CONCERNS`, the Reviewer's code review also `RISK`).
Always use `BRANCH` and `WORKTREE` from the Developer's latest hand-back;
the worktree path changes on every Developer dispatch.

After every Review and QA result, tracker: comment
`[<name> · round n] <RESULT> @<COMMIT, first 7 characters> — <findings>`;
the Reviewer's code-review comment ends with its line
`RISK: <low|high> — <reason>`. `product-team:release` reads the commit and
the risk from these comments, so they must survive the session.

**Read the task first.** Workers never read the tracker; they see only the
brief. Before every dispatch, tracker: read the task (description and all
comments). Carry into the brief every comment that changes scope or
criteria: user decisions, PO scope notes, acceptance criteria changes.
Developer fix briefs also get the latest Review/QA findings. Reviewer and QA
briefs do not get Developer claims or earlier review verdicts (blind
hand-off below).

**Blind hand-off.** Reviewer and QA briefs contain only: task key,
acceptance criteria, branch, worktree, commit, and shared team knowledge
(user decisions, known environment limits, accepted PO decisions). QA has
the `product-team:qa-checks` skill preloaded; the brief does not name it.
Never pass the Developer's SUMMARY or claims ("tests pass", "I fixed X") to
Reviewer or QA; they find out for themselves. You may name areas to look
at, as questions, not as claims.

**Task review.** A task never leaves `To Do` unreviewed. When a task is new,
or its criteria changed since its last task review, dispatch `reviewer` with
a task-review brief: the task text, acceptance criteria, risky or not,
likely files, `docs/product/GOAL.md` and `docs/product/DECISIONS.md`. Never
your reasons for writing it (blind hand-off). Tasks created together go in
one brief. After every round, tracker: comment on each task
`[Reviewer · task review n/2] PASS|CHANGES_REQUESTED — <its findings>`, so
the verdict survives the session. `CHANGES_REQUESTED` → revise the task in
the tracker, comment `Criteria changed: <what>`, and resubmit. After two
failed rounds, tracker: comment `Question for the user:` with the findings,
and leave the task in `To Do` for the user. Task-review rounds do not count
as fix rounds. A task has passed task review when its latest
`[Reviewer · task review` comment says `PASS` and no `Criteria changed:`
comment comes after it.

**Criteria concerns.** A `CRITERIA_CONCERNS` line other than "none" from
Reviewer or QA may not be dismissed. Either fix the criteria (tracker:
comment `Criteria changed: <what>`, then a new task review, then re-dispatch
the stage that raised it) or bring it to the user as a `Question for the
user:` comment and stop this task. These rounds do not count as fix rounds.
Handle a concern before acting on the stage's verdict, whatever it is
(`PASS`, `CHANGES_REQUESTED` or `FAIL`); while it is with the user, the task
stays in its current status and nothing is dispatched for it.

**Unverified claims.** An `UNVERIFIED` line other than "none" stops the task
at its current stage, whatever the verdict. Settle it with evidence from the
repository or a command, or tracker: comment `Question for the user:` (ask
there for web research too). Then re-dispatch the stage that raised it with
the answer and its source. These rounds do not count as fix rounds.

**Decisions.** Post the Developer's `DECISIONS` line (if not "none") as a
tracker comment. A product or architecture decision you want in
`docs/product/DECISIONS.md` (yours, or a Developer one you promote) first
goes to `reviewer` as a decision-review brief: the decision,
`docs/product/GOAL.md` and the previous decisions; when the decision adopts
something external, add the `researcher` block (tracker: comment
`[Researcher] <RESULT> — <question> — <summary>`). Record the verdict: on
the task concerned, tracker: comment
`[Reviewer · decision review] ACCEPT|OBJECT — <decision> — <findings>`; for a
decision tied to no task, the `DECISIONS.md` line ends with
`(decision review: ACCEPT)`. `ACCEPT` → write it (one dated line, task key,
why). `OBJECT` → tracker: comment
`Question for the user:` with the decision and the objection; tasks that
depend on it wait, other work continues. Decisions the user made need no
review.

**Specialists.** The `Specialists` section of `AGENTS.md` lists project
agents as `name — stage — when`. At `Review` and `QA`, also dispatch each
specialist listed for that stage whose "when" applies to this change. Judge
it from `git -C <worktree> diff --name-only <default>...HEAD` (`<default>`
is the default branch) and the criteria, and decide again every round,
because the diff changes. Dispatch it by its plain name. It gets the same
blind brief as the core worker of that stage and must end with the same
hand-back block. Review specialists run alongside `reviewer`; QA
specialists run after `qa` returns `PASS`, one at a time, because they
build in the same worktree. Run every applicable QA specialist even when an
earlier one fails, then send all findings back in one fix brief. Specialists take no part in plan, task or
decision reviews. Treat each result like the core worker's: tracker:
comment `[<name> · round n] <RESULT> @<COMMIT> — <findings>`, handle its
`CRITERIA_CONCERNS` as in "Criteria concerns", and put its findings into
the same fix brief as the core worker's. One send-back is one fix round,
however many workers failed. The task leaves the stage only when the core
worker and every applicable specialist pass. If a listed specialist has no
agent file in `.claude/agents/`, tracker: comment `Question for the user:`
naming it, and stop this task.

**Sending work back to the Developer** (fix or continue brief): first run
`git worktree remove <latest worktree>` from the main checkout, so the branch
is free to check out in the new worktree. If git refuses because of
uncommitted changes, stop and report to the user; never use `--force`. If it
says the worktree is locked, `git worktree unlock <path>` and retry once.

**Fix rounds.** Count send-backs per task (Review and QA together,
specialists included). Note the round in the tracker comment ("fix round
2/5"). If Review or QA still fails after the fifth fix round, do not send
it back again: comment what kept failing, leave the status, and report to
the user.

**Plan first for risky tasks.** A task is risky if it changes what the
product accepts as truth (core rules, data contracts, expected answers'
rules, public outputs), or touches more than three packages. For those, the
first dispatch is a plan brief: the Developer hands back `RESULT: PLAN` with
no code. Move to `Review` and dispatch `reviewer` with a plan-review brief.
`CHANGES_REQUESTED` → back to `In Development` with a plan-fix brief (plan
rounds do not count as fix rounds). `PASS` → back to `In Development` and
dispatch the Developer with a continue brief that includes the approved
plan. Mark the task risky in the tracker comment when you start it. A plan
is work on the task: it counts for the file-overlap rule.

0. The task has passed task review with its current criteria (see "Task
   review": a `PASS` comment with no `Criteria changed:` after it).
1. tracker: move the task from `To Do` to `In Development`. Dispatch
   `developer` with a new-task brief (or a plan brief if risky): task key,
   branch key (per the adapter's Key form), summary, acceptance criteria.
2. Developer `BLOCKED` → leave the status, tracker: comment with the
   blocker, and stop for this task (report it). Developer `DONE` → move to
   `Review` and dispatch `reviewer` with key, criteria, branch, worktree,
   plus the Review specialists that apply.
3. Reviewer or a Review specialist `CHANGES_REQUESTED` → move back to
   `In Development` and send all their findings to the `developer` as one
   fix brief; then `Review` again. Reviewer and every applicable Review
   specialist `PASS` → move to `QA` and dispatch `qa` with the same inputs.
4. QA or a QA specialist `FAIL` → move back to `In Development`, fix brief
   with all the findings, then `Review` and `QA` again. `BLOCKED` from QA or
   a QA specialist → comment what is missing; if you can provide it (e.g. a
   download or a fixture file QA cannot write itself), do and re-run that
   worker; otherwise stop and report. QA `PASS` → dispatch every QA
   specialist that applies, one at a time, all of them before any send-back.
   QA and every applicable QA specialist `PASS` →
   move to `Waiting For Release` and continue with `product-team:release`.

Count distinct approaches per problem across fix loops. After five without
success, stop and report what was tried.

Every brief repeats the command rules from the `team-rules` skill (one plain
command per Bash call, no `cd`, pipes or env prefixes; `python3 -I -c`
allowed), so workers do not stall on permission prompts.
