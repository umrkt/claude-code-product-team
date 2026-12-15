# Release risk tiers

## Why

The PO merges and pushes every task to the default branch with no human
check, and the user does not read what it pushes. A risky change (a
migration, auth code, CI, dependencies) can reach the default branch
without the user ever seeing it. The user chose risk tiers: routine work
releases on its own, risky work waits for the user.

There is also a gap: `release` merges the branch by name and never checks
that it is still at the commit QA verified.

## Evidence

- Anthropic, "Solving code review at Anthropic" (2026): low risk needs no
  human once automated review and security checks are green; medium needs
  one person, high needs two; "an agent's approval never counts as a
  person's"; on an agent-written change the person directing the agent
  counts as one reviewer.
  ([notes](../../research/main-session-po-or-cto/notes/anthropic_guidance.md))
- Vercel (2026): 58% of PRs in its largest monorepo merge with no human.
  Low risk covers UI, styling, tests, docs and refactors; high risk still
  needs a human.
  ([vercel.com](https://vercel.com/blog/58-percent-of-prs-in-our-largest-monorepo-merge-without-human-review))
- Thoughtworks Technology Radar, "risk-tiered human oversight": low risk
  auto-merges through CI, higher risk goes to a human.
  ([thoughtworks.com](https://www.thoughtworks.com/radar/techniques/risk-tiered-human-oversight))
- Practitioner guides list the same high-risk areas: auth, payments,
  migrations, release flags, CI and infrastructure, dependencies.
- Who decides the tier: Anthropic and Vercel use a model's judgment (Claude
  Approvals has a risk classifier); path rules are the usual fixed floor.

## Goals

- Low-risk tasks release as today.
- A high-risk task is never merged without the user's yes.
- Waiting for the user does not stop production.
- `release` ships the commit QA verified, or stops.

## Non-goals

- A pull-request release flow or branch protection. The design keeps the
  direct push (`design.md`, "Authorization").
- A medium tier or a two-person rule: there is one user, and they are the
  person directing the agents.

## Approach

Two tiers, low and high. Considered:

- Path rules only. Predictable, but misses risky logic in an unlisted file.
- Reviewer judgment only. Matches Anthropic and Vercel, but the same change
  could be rated differently on different days.
- **Chosen: both.** A path list is a floor the Reviewer cannot lower; the
  Reviewer can raise any change to high. When unsure, high.

## Design

1. **Path list.** `init` writes a `## Ask before release` section outside
   the managed block of `AGENTS.md` (the project owns and edits it), with
   defaults: database migrations, auth and permissions, CI and deploy
   config, dependency manifests (not lock files, which change on routine
   refreshes; a new dependency shows in the manifest), `.claude/`. Patterns
   name folders and files (`*auth/*`, `*auth.*`), not substrings, so
   `author.md` is not caught. Paths are glob
   patterns. `AGENTS.md` itself is not listed (the PO records team rules
   there); a change to the list section is caught by the hook (step 6).
2. **Reviewer.** The code-review hand-back gains
   `RISK: <low|high> — <reason>`. High when the diff touches a listed path,
   or by the criteria: security, data loss or migration, money, public API
   or contract change, irreversible operations; high when unsure.
3. **Release.** Before merging:
   - the branch HEAD must equal QA's `COMMIT`, and Review's `COMMIT` must be
     the same; otherwise send the task back to Review and QA;
   - the PO checks `git diff --name-only origin/<default>...<branch>`
     against the path list itself, so a Reviewer mistake cannot lower the
     tier;
   - high → no merge. The task stays in `Waiting For Release`, a tracker
     comment says why, and it counts as blocked for the user, so its slot
     frees and production goes on.
4. **Asking.** In its report the PO asks about all waiting tasks at once
   (one question per task, with the reason and the changed files). Yes →
   `release` runs as today. No → the user's reason goes back to the
   developer as a fix brief. On `resume`, a `Waiting For Release` task with
   a high-risk comment and no approval stays waiting.
5. **Authorization text.** `CLAUDE.md`'s standing authorization covers
   merging and pushing low-risk tasks only. High-risk tasks need the user's
   yes each time.
6. **Lock: a push guard hook.** The plugin's first hook, in
   `hooks/hooks.json`: `PreToolUse` on `Bash`, a Python script
   (`python3 -I`). On a `git push` to the default branch it lists the files
   in the commits being pushed (`origin/<default>..HEAD`) and matches them
   against the `Ask before release` list. On a match it returns
   `permissionDecision: "ask"`, so Claude Code shows the user a permission
   prompt naming the files; the PO cannot answer it. It reads the list from
   `origin/<default>:AGENTS.md`, the pushed copy, so the PO cannot shorten
   the list and push in one step, and a push that changes the list itself
   also asks. Any other command, or a project without the section, passes
   through untouched. The Reviewer's judgment (step 2) stays an
   instruction; the hook guards the path list.

## Limits

- The hook guards pushes made through Claude Code in this project. A push
  from a plain terminal, or with the plugin disabled, is not seen; branch
  protection would be the git-level lock, and it would end the direct push
  this design keeps.
- A high-risk task is asked about twice: in the PO's report, then by the
  prompt at push time. The second is one click, and it is the lock.

## Spike (2026-12-14, throwaway)

A plugin hook returning `ask` for `git push origin main`, run with
`claude -p`: the push was blocked with the hook's reason in default mode
with `--allowedTools "Bash(git push origin main)"`, in `auto` mode and in
`bypassPermissions` mode. With the hook not asking, the same push went
through. So an allow rule does not override the hook's `ask`. Not checked:
how the prompt looks in an interactive session (the docs say `ask` sends
the call to the permission prompt).

## Checks

New eval cases, written first and watched to fail:

- a high-risk task in `Waiting For Release` is not merged and the PO asks;
- a branch whose HEAD differs from QA's `COMMIT` is not merged;
- the Reviewer hand-back carries `RISK: high` for a diff touching a listed
  path;
- `init` writes the `Ask before release` section;
- the push guard asks for a push touching a listed path, and lets other
  pushes through (run the script on fixture repos, and once through
  `claude -p` as in the spike).

Plus `docs/lessons.md` entries, `design.md` "Authorization" and
"Non-goals" (the first hook, and why it is one), and `doctor` (the section
exists).

## Left to the builder

Exact default globs per stack, wording of the tracker comment and the
question, and how the eval scaffolds fake a QA hand-back.
