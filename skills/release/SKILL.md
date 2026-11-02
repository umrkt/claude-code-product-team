---
name: release
description: 'Use when the PO releases a task in Waiting For Release: merge into the default branch, test, push, move to Done and clean up.'
user-invocable: false
---

# Release one task

One task at a time, from the main checkout (not a worktree), which stays on
the default branch from `AGENTS.md` (`<default>` below). `<KEY>` is the task
key in the tracker's form: `ACME-12` for Jira, `#12` for GitHub and GitLab.
`<branch-key>` is the branch key per the adapter's Key form (`ACME-12`,
`12`).

0. `git status --porcelain` must be empty; otherwise stop and report.
1. `git fetch origin`, then `git pull --ff-only`.
2. `git merge --no-ff feature/<branch-key>-<slug> -m "<KEY>: <summary>"`
   - Conflict → `git merge --abort`, tracker: move the task to
     `In Development`, send the `developer` a fix brief to rebase on the
     default branch (`product-team:run-task`, "Sending work back"), then `Review` and
     `QA` again.
3. The Test command from `AGENTS.md` on `<default>` (plus any suite the
   change touched).
   - Red → `git reset --hard ORIG_HEAD` (only this local, unpushed merge),
     then the same send-back path as a conflict. Never push red.
4. Green → `git push origin <default>`. Never force-push.
5. tracker: comment with what changed, merge SHA, checks run and their
   result. tracker: move the task to `Done`, then tracker: close. If the task
   settled a product or architecture decision, take it through decision
   review (`product-team:run-task`, "Decisions") before adding it to
   `docs/product/DECISIONS.md` on `<default>`, then commit and push it right
   away (`product-team:production-line`, "Push what you write"), so the release ends with
   nothing unpushed.
6. Clean up: `git worktree remove <worktree>` (if locked,
   `git worktree unlock <worktree>` first; never `--force`) and
   `git branch -d feature/<branch-key>-<slug>`. Also delete this task's leftover
   automatic branches: `git branch --list 'worktree-agent-*'`, then
   `git branch -d <name>` for each one whose agent worked on this task (the
   names match the worktree paths in the hand-backs). `-d` refuses unmerged
   branches; leave those and never use `-D`.
7. If another task was parked because its files overlap this one, it may
   start now: it rebases on the new default branch before Review and QA.
