---
name: resume
description: 'Use when the PO starts a production run ("continue production"): reconcile the tracker with git, then pick the next batch of tasks.'
user-invocable: false
---

# Resume ("continue production")

Do this at the start of every production run, before picking new work.
`<default>` is the default branch from `AGENTS.md`; `<KEY>` is a task key
in the tracker's form (`ACME-12` for Jira, `#12` for GitHub and GitLab).

0. Preconditions, in the main checkout: `git status --porcelain` is empty,
   the current branch is `<default>`, and after `git fetch origin` local
   `<default>` equals `origin/<default>`. If any fails, stop and report: new
   worktrees branch from `origin/<default>`, so an unpushed default branch
   gives workers stale instructions.
1. tracker: list-open, then `git worktree list` and
   `git branch --list 'feature/*'`.
2. A task counts as released when
   `git log <default> --merges --oneline --grep '^<KEY>: '` finds its release
   merge commit (`product-team:release` writes `<KEY>: <summary>`). `--merges` keeps a
   PO doc commit that mentions the key from counting as a release. The trailing `: ` keeps
   `ACME-1` from matching `ACME-12`, and `#1` from matching `#12`.
3. Ignore `Done` and `To Do` tasks here. Reconcile the others so the tracker
   matches git, and note each change for the report:
   - released but not `Done` → tracker: move to `Done`, then tracker: close;
   - `Waiting For Release`, not released, branch exists → run `product-team:release`;
   - `In Development`/`Review`/`QA`/`Waiting For Release`, not released, and
     no `feature/<branch-key>-*` branch (branch key per the adapter's Key
     form) → tracker: move back to `To Do`.
4. Continue each remaining in-progress task from its status on its existing
   branch; never open a second branch or restart it:
   - `In Development` → `git worktree remove <its worktree>` if it has one
     (`product-team:run-task`, "Sending work back") and dispatch `developer` with a
     continue brief naming the branch;
   - `Review` / `QA` → dispatch `reviewer` / `qa`, plus the applicable
     specialists of that stage (`product-team:run-task`, "Specialists"), with the branch
     and its worktree from `git worktree list` (if none, send a continue
     brief first);
   - `Waiting For Release` → `product-team:release`.
5. Run a rolling queue: keep up to 3 tasks in progress at once. Whenever a
   slot frees (a task reaches `Done`, or stops blocked for the user), pick
   the next `To Do` task in board order that is not blocked by an open task
   (the tracker's "blocked by" marks) and whose likely files do not overlap
   any task in progress, plans included. If unsure about overlap, wait for
   the slot that frees it. Before picking, check whether a retro is due.
   A `To Do` task without a passed task review in its comments
   (`product-team:run-task`, "Task review") gets one first; one whose second round
   failed waits for the user.
6. Run each task with `product-team:run-task`; Developers run in the background,
   concurrently. Report to the user when nothing more can be started and
   the running work is finished or blocked, or on a stop rule in
   `product-team:production-line`. No per-task chat notes; the tracker board shows progress.
