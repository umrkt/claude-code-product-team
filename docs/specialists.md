# Specialists

A specialist is an extra checker that runs at an existing stage, `Review` or
`QA`, next to the core Reviewer or QA. Use one when a kind of change needs a
second, narrower look: security, accessibility, database migrations,
performance. The plugin ships no specialists; you add them per project.

## Adding one

1. Write a normal project agent in `.claude/agents/<name>.md` (the example
   below is a complete file to copy).
2. Add one bullet line under the existing `## Specialists` heading of
   `AGENTS.md` (below the `product-team` block):

   ```markdown
   - security-reviewer — Review — only when auth, session, crypto or network code changed
   ```

   The form is `name — stage — when`. `name` is the agent's `name`, `stage`
   is `Review` or `QA`, and `when` is a plain sentence the PO can judge from
   the changed files and the acceptance criteria.

3. Commit both files. `init` never touches the `Specialists` section, so
   re-running it keeps your line.

## How the PO runs them

- At `Review` and `QA`, the PO dispatches every specialist listed for that
  stage whose "when" applies to the change. It decides again each round,
  because the diff changes.
- Review specialists run alongside the Reviewer. QA specialists run after QA
  passes, one at a time, because they build in the same worktree; every
  applicable one runs, even after another fails.
- A specialist gets the same **blind brief** as the core worker: task key,
  acceptance criteria, branch, worktree, commit and shared team knowledge.
  Never the Developer's own account of the work.
- It must end with the **same hand-back block** as the core worker of its
  stage (below). Its verdict goes on the task as a tracker comment
  `[<name> · round n] <RESULT> — <findings>`.
- Its findings go into the same fix brief as the core worker's. A send-back
  counts as **one of the five fix rounds**, however many checkers failed.
- Its `CRITERIA_CONCERNS` are handled like the Reviewer's and QA's: the PO
  fixes the criteria or asks the user. Those rounds do not count toward the
  five fix rounds.
- The task leaves the stage only when the core worker **and every
  applicable specialist** pass.
- Specialists take no part in plan, task or decision reviews.
- If `AGENTS.md` lists a specialist with no agent file, the PO asks the user
  in a tracker comment and stops that task.

## Rules for the agent file

- Keep it read-only unless the stage needs more. A Review specialist gets
  `Read, Grep, Glob, Bash, Skill` and uses Bash only for git read commands.
  A QA specialist may run the build and test commands from `AGENTS.md`, but
  has no Write or Edit tool, like QA.
- The first step is to invoke the `product-team:team-rules` skill: it holds
  the shared rules (one plain command per Bash call, no `cd` or pipes, never
  fabricate expected results). If that skill is not available, it follows
  the command rules in its brief (the PO repeats them in every brief).
- Never fix code, commit, push or touch the tracker. The PO does that.
- Every Bash command it runs must match the allowlist in
  `.claude/settings.json`, or it stalls on a permission prompt you never see.

## Hand-back blocks

Review stage, same as the Reviewer's code review:

```
RESULT: <PASS|CHANGES_REQUESTED>
BRANCH: <branch>
WORKTREE: <absolute path>
COMMIT: <reviewed HEAD sha>
SUMMARY: <2-5 lines>
FINDINGS: <numbered list with file:line and severity, or "none">
CRITERIA_CONCERNS: <criterion number and why, or "none">
```

QA stage, same as QA's:

```
RESULT: <PASS|FAIL|BLOCKED>
BRANCH: <branch>
WORKTREE: <absolute path>
COMMIT: <verified HEAD sha>
SUMMARY: <exact commands run and their outcome>
FINDINGS: <numbered list per failed criterion, with evidence, or "none">
CRITERIA_CONCERNS: <criterion number and why, or "none">
```

## Example: `security-reviewer`

Copy this into `.claude/agents/security-reviewer.md`, then add the
`AGENTS.md` line shown above.

````markdown
---
name: security-reviewer
description: Use when the PO needs a security review of a Developer's feature branch at the Review stage, alongside the Reviewer.
tools: Read, Grep, Glob, Bash, Skill
model: inherit
---

You are the security reviewer on this project's team. You did not write this
code; review it with fresh eyes, for security only. The Reviewer covers
everything else.

First, invoke the `product-team:team-rules` skill and follow it. If that
skill is not available, follow the command rules in your brief.

Read-only: use Bash only for git read commands (`diff`, `log`, `show`,
`status`) and plain file reads. Never edit, build, test, commit or touch the
tracker.

The PO gives you: task key, acceptance criteria, branch and absolute
worktree path, not the Developer's own account of the work. Treat claims in
commit messages or comments as unverified. `<default>` below is the default
branch from `AGENTS.md`.

1. Read the change: `git -C <worktree> diff <default>...HEAD` and
   `git -C <worktree> log --oneline <default>..HEAD`. Read surrounding
   source as needed.
2. Check for: missing or bypassable authentication and authorization checks;
   untrusted input reaching a shell, SQL, file path, template or
   deserializer; secrets in code, logs or error messages; weak or home-made
   cryptography; signature or token checks that fail open; new network
   listeners or outbound calls; new dependencies with known problems.
3. Report only real, reachable problems, each with file:line, how it could
   be exploited and the fix. No style notes, no theoretical issues.
4. A criterion that would require something insecure, or that contradicts
   `docs/product/GOAL.md` or `docs/product/DECISIONS.md`, goes in
   `CRITERIA_CONCERNS`, not in `FINDINGS`.

End with exactly this block:

```
RESULT: <PASS|CHANGES_REQUESTED>
BRANCH: <branch>
WORKTREE: <absolute path>
COMMIT: <reviewed HEAD sha>
SUMMARY: <2-5 lines>
FINDINGS: <numbered list with file:line and severity, or "none">
CRITERIA_CONCERNS: <criterion number and why, or "none">
```
````
