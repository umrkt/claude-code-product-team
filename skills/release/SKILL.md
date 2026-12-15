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

Before merging, check what you would release. tracker: read the task's
comments and take the latest `[Reviewer · round n]` and `[QA · round n]`
comments (`run-task`).

a. **The verified commit.** `git rev-parse --short=7 feature/<branch-key>-<slug>`
   must equal the `@<sha>` of the latest QA comment, and the latest Reviewer
   comment must carry the same `@<sha>`. Otherwise code reached the branch
   that Review or QA did not see: tracker: move the task to `Review`,
   comment `Branch moved past the verified commit; Review and QA again`, and
   run Review and QA on the current HEAD (`product-team:run-task`). Do not
   merge.
b. **The risk.** The task is high risk when the latest Reviewer comment says
   `RISK: high`, or when a file in
   `git diff --name-only --no-renames origin/<default>...feature/<branch-key>-<slug>`
   matches a pattern in `## Ask before release` of `AGENTS.md` (check this
   yourself; the Reviewer may have missed it). Patterns match like Python's
   `fnmatch`: `*` matches any characters, `/` included, so `.github/*`
   matches `.github/workflows/ci.yml`.
c. **High risk needs the user.** Look at the comments after the latest QA
   comment:
   - `[User] approved release`, or a user reply of yes to a
     `Question for the user: release <KEY>?` comment (a later `[User]`
     comment or one with no role prefix) → approved. If the yes came as a
     reply, first tracker: comment `[User] approved release`. Go on.
   - A user reply of no → tracker: move the task to `In Development`,
     comment `[User] release declined: <their reason>`, and send the
     `developer` a fix brief with that reason (`run-task`, "Sending work
     back"). It counts as a fix round.
   - A `Question for the user: release <KEY>?` with no reply yet → do not
     ask again; leave the task in `Waiting For Release` and stop this
     release.
   - None of these → tracker: comment `Question for the user: release <KEY>?
     High risk: <reason>; files: <the listed files>`, leave the task in
     `Waiting For Release` and stop this release.

   A stopped task counts as blocked for the user, so its slot frees and
   production goes on; ask about all waiting tasks together in your report.
   When the user says yes in chat, tracker: comment `[User] approved
   release` and run this release again. The push then shows the user a
   permission prompt from the push guard hook, which is expected.

Low risk, or approved: go on.

1. `git fetch origin`, then `git pull --ff-only origin <default>` (name the
   remote and branch: the default branch may have no upstream set).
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
   - Push refused (the user declined the push guard's prompt, or nobody
     could answer it) → `git reset --hard ORIG_HEAD` (only this local,
     unpushed merge), tracker: comment `Push not approved; merge undone,
     waiting for release`, leave the task in `Waiting For Release` and go
     on with other work. An unpushed merge left on `<default>` would stop
     every later release and `resume`.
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
