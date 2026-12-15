# Notes from the Claude Code docs and blog (2026-12-13)

What the current Claude Code documentation and engineering blog say that
bears on this plugin, and what to change because of it. Each recommendation
was checked against the plugin's files as of commit `b7e311a`.

Some reads were partly summarized by the fetch tool (the long `sub-agents`
and `hooks` pages). Items marked **(verify)** rest on those parts or on
behavior the docs leave open. Check them with `claude --debug`,
`claude plugin validate . --strict` or an eval before you build on them.

## Sources

| # | Source | Main takeaway for us |
|---|---|---|
| 1 | [docs/agents](https://code.claude.com/docs/en/agents) | Overview of subagents, teams and workflows; plugin agents have the lowest scope priority and can be shadowed |
| 2 | [docs/sub-agents](https://code.claude.com/docs/en/sub-agents) | Full frontmatter list; plugin agents ignore `hooks`, `mcpServers`, `permissionMode`, `initialPrompt`; custom subagents start in the background |
| 3 | [docs/worktrees](https://code.claude.com/docs/en/worktrees) | `isolation: worktree` base, lifetime and cleanup; `.worktreeinclude`; shared `settings.local.json` |
| 4 | [docs/agent-teams](https://code.claude.com/docs/en/agent-teams) | Experimental; with teams enabled, named subagents launch as teammates and lose `skills:` |
| 5 | [docs/workflows](https://code.claude.com/docs/en/workflows) | Scripted orchestration; plugins can ship `workflows/`; no mid-run user input, no I/O in the script |
| 6 | [docs/hooks-guide](https://code.claude.com/docs/en/hooks-guide) | Hooks are context and automation, not enforcement; `SessionStart` `compact` re-injects context |
| 7 | [docs/hooks](https://code.claude.com/docs/en/hooks) | Full event list; plugin `hooks/hooks.json`; `SubagentStop` can send a subagent back; hooks run inside subagents |
| 8 | [docs/memory](https://code.claude.com/docs/en/memory) | `AGENTS.md` is read only when no `CLAUDE.md` exists, so `@AGENTS.md` is right; CLAUDE.md is advisory; keep it under 200 lines |
| 9 | [blog: Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/) | Rules that helped older models can now cost tokens without gains; keep retry limits, approvals and boundaries; measure every removal |
| 10 | [blog: Safely scaling multi-agent teams](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/) | Isolation at the OS, network and credential layers; per-agent branches with a gated merge; stop the team on a monitor block |
| 11 | [blog: Dynamic workflows](https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/) | Separate contexts fix laziness, self-preference and drift; panels must earn their cost |
| 12 | [blog: Which model](https://claude.dev/blog/which-claude-model-should-you-build-with/) | Opus 5.5 at `medium` is the default; Sonnet for scoped repeated work; Haiku for cheap side tasks; effort is a finer dial than model |
| 13 | [blog: Verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/) | Run the app end to end; tie verdicts to a commit; checks the author cannot edit; escalate after three failed rounds |
| 14 | [blog: Code review at Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/) | Parallel finders, verifiers vote, findings tagged Important / Nit / Pre-existing; convergence rules |
| 15 | [blog: The work after you open a PR](https://claude.dev/blog/the-work-after-you-open-a-pr/) | `/ship` and `/steward` watch a PR; Claude never merges; branch protection is the real gate |

## What still holds

The docs confirm most of the design:

- **Subagents, not teams**, for focused work where only the result matters
  (2, 4). The dev → review → QA chain is sequential, which the teams page
  says suits subagents.
- **The finder is never the verifier.** All three blog posts on review and
  verification use a separate, fresh-context checker (11, 13, 14).
- **Plugin files load as skills.** Plugin agents ignore `hooks`,
  `mcpServers` and `permissionMode` (2), so the plugin can only shape
  behavior through tools, skills and the project's settings, which is what
  it already does.
- **Tools lists, not prompts, restrict agents.** `reviewer`, `qa` and
  `researcher` already have no `Edit`/`Write`, and no worker has `Agent`,
  so nesting is off (2). They keep `Bash`, so read-only still depends on
  instructions and the project deny list.
- **`CLAUDE.md` with `@AGENTS.md`** is the documented way to load
  `AGENTS.md` (8). Every non-fork subagent gets the CLAUDE.md hierarchy,
  `AGENTS.md` included.
- **Tracker and git as the only state.** Teams' task lists and auto memory
  are machine-local and do not survive `/resume` cleanly (4, 8).
- **Retry limits and human approvals** are the parts of a harness the
  unhobbling post says to keep (9).

## Corrections to our own docs

- **"Permission prompts you never see."** Background subagents' prompts
  show up in the main session and name the subagent (2). The risk is a
  prompt nobody notices, not an invisible one. A `Notification` hook with
  `permission_prompt` can alert the user, but it cannot answer the prompt (6).
- **Worktree base.** `isolation: worktree` uses `worktree.baseRef`, default
  `"fresh"`: the remote default branch through `origin/HEAD`. It fetches
  only when the repo was not fetched in the last 24 hours (3). The PO's own
  `git push` updates `origin/<default>` locally, so pushed docs are seen;
  that is why "push what you write" works. A commit pushed from elsewhere
  may not be.
- **Subagent worktrees do not load the worktree's own `CLAUDE.md` or
  `.claude/rules/`**; they use the main checkout's (3). A rule added on a
  feature branch does not reach the developer until it is on the default
  branch.
- **"Don't ask again"** writes to the main checkout's
  `.claude/settings.local.json` and applies to every worktree (3).

## Recommended changes

Ordered by value. "Verified gap" means the plugin's files were checked and
the gap is real.

### High

0. **The plugin's `agent` setting is deprecated** (verified with
   `claude plugin validate`, CLI as of 2026-12-13): "A plugin's `agent`
   setting is deprecated and will stop applying in a future release. Tell
   people to set `agent` in their own settings or pass --agent." The whole
   design makes the PO the main agent through `settings.json`
   `{"agent": "po"}`. Change: `init` writes `"agent"` into the project's
   `.claude/settings.json` (it already writes that file), `doctor` checks it,
   and the README tells users. Keep the plugin setting until it stops
   working, for projects set up earlier. This also removes the user-scope
   install risk: a project without the setting never gets the PO.
   **Done:** `init` writes `"agent": "product-team:po"` and `doctor` has a
   `main agent` check (evals `init-node-github`, `doctor-main-agent-missing`).
   The plugin's own `settings.json` is removed (eval
   `plugin-no-main-agent`). An entry skill is deferred until the team runs
   where the `agent` setting is ignored (Cowork cloud, hosted sessions); see
   [research/plugin-main-agent/report.md](research/plugin-main-agent/report.md).
   The PO stays the main session, with no CEO or CTO agent above it; see
   [research/main-session-po-or-cto/report.md](research/main-session-po-or-cto/report.md).
1. **Release the verified commit, not the branch name** (verified gap).
   `release` merges `feature/<key>-<slug>` but never checks that the branch
   is still at the `COMMIT` QA verified, or that Review and QA saw the same
   commit. "A passing review on an out-of-date commit means nothing" (13).
   Change: in `run-task`, QA must verify the commit Review passed; in
   `release`, `git rev-parse <branch>` must equal QA's `COMMIT` before the
   merge, else send it back through Review.
   **Done:** Review and QA comments carry `@<sha>`, and `release` checks
   both against the branch HEAD (eval `release-commit-mismatch`). The same
   change added release risk tiers and the push guard hook; see
   [superpowers/specs/2026-12-14-release-risk-tiers-design.md](superpowers/specs/2026-12-14-release-risk-tiers-design.md).
2. **Guard against agent teams** (4). When
   `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` is set, a subagent dispatched
   with a `name` launches as a teammate: `skills:` is not applied (no
   `team-rules`, no `qa-checks`), teammates can message each other (which
   breaks blind review) and they inherit the lead's permission mode.
   Change: the PO dispatches workers without `name`; `doctor` warns when the
   variable is set.
3. **Finding severity and convergence in review** (14, 13). Tag every
   finding `Important`, `Nit` or `Pre-existing`. Only `Important` findings
   cause `CHANGES_REQUESTED`; `Pre-existing` ones become new backlog
   candidates, not fix rounds. In fix rounds the PO gives the reviewer the
   earlier findings (not the developer's claims) so it checks them and does
   not raise the same finding twice; the reviewer flags a class of bug, not
   one line. This keeps blind review intact and cuts rounds (the post reports
   mean reviews to pass falling from 2.08 to 1.32).
4. **A project `verify` skill for QA** (13). "Running the app end to end
   matters more than tests." `init` (or the skeleton task) records how to
   boot and drive the product (CLI run, HTTP calls, browser); QA uses it and
   reports the step that failed.
5. **Flaky tests** (13). Developer rule: never skip, add sleeps or retry a
   flaky test until it passes; find the cause, or delete it and record why
   in `DECISIONS` of the hand-back.
6. **Escalate earlier, keep the cap** (13, 14). Both posts bring in a human
   after three failed rounds. Keep five as the hard stop, but at the third
   send-back the PO asks the developer for a different approach (plan brief)
   instead of another patch.
7. **Re-inject state after compaction** (6, 7). A plugin `hooks/hooks.json`
   with a `SessionStart` hook for `compact` and `resume` that prints a few
   lines: run `product-team:resume`, the default branch, `git status
   --short`. It enforces nothing, which fits the design's no-enforcement
   rule, but it is the first hook, so `design.md`'s non-goals need a
   sentence on context hooks. **(verify** the plugin hook format with
   `claude plugin validate`.) **Deferred:** no PO has been seen losing its
   place after compaction, compaction already re-attaches invoked skills
   (so `team-rules` survives), and re-running `resume` could dispatch a task
   whose background agent is still running.

### Medium

8. **`.worktreeinclude`** (3). Gitignored files such as `.env` are not in a
   new worktree, so tests that need them fail in the developer's and QA's
   checkout. `init` offers a `.worktreeinclude` when it finds such files.
9. **Per-role `model` and `effort`** (2, 12). All agents use
   `model: inherit`, so a Fable session runs every worker on Fable. Options:
   keep `inherit` for the PO and developer (code edits and judgment stay on
   the main model); `researcher` on `sonnet`; consider `effort` per role.
   `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` overrides any `model:` set. This is
   a product decision; measure it with evals first.
10. **`maxTurns` as a backstop** on workers (2). A runaway worker returns a
    partial result that can be resumed, instead of running for hours.
    **(verify** it is honored for plugin agents.)
11. **Validate hand-back blocks with `SubagentStop`** (7). A command hook,
    matcher `^product-team:(developer|reviewer|qa|researcher)$`, that sends
    the worker back once (`decision: "block"`) when its last message has no
    `RESULT:` line. Check `stop_hook_active` to avoid loops. Only worth it if
    evals show malformed hand-backs.
12. **Rule audit** (9). The unhobbling post reports cost rising 11–89% from
    verification rituals, extra review steps and booster words with no
    accuracy gain. Run `/doctor prompt-audit` on the agents and skills,
    replace capitals and "never" lists with the reason, and give each rule in
    `docs/lessons.md` the eval that pins it. Remove a rule only when an eval
    shows no regression.
13. **Unique agent names** (1, 2). Plugin agents have the lowest scope
    priority, and the PO dispatches `product-team:<name>`, which is scoped,
    so shadowing is not a problem today. Keep it that way: never dispatch the
    bare name.
14. **Independent oracles in QA** (13). Expected results come from the
    source; property tests (round-trip, idempotency, invariants) and
    differential tests against the old behavior add checks that do not share
    the implementer's bias. Add them to `qa-checks` as options.

### Low or later

15. **Workflow scripts for review fan-out** (5, 11). A plugin can ship
    `workflows/` (run as `/product-team:<name>`). Review with parallel
    finders and a verifier fits the pattern, but scripts have no mid-run
    input, no file or shell access, it is unclear how `agent()` picks a
    plugin agent type, and workflows can be disabled per account. Revisit
    when the single reviewer's false positives are measured.
16. **Optional PR release mode** (15). Keep the local `--no-ff` release as
    the default. A `Release: pr` mode would push the branch, open a PR, let
    the user run `/steward <PR>` (user-typed, not callable by the PO) and
    never merge; `doctor` would then require branch protection instead of
    failing on it. Only if users ask.
17. **Stronger isolation** (10). The scaling post isolates each agent in a
    VM with no credentials and lets a separate job merge. For this plugin
    that means documenting a container or sandbox setup, not building one.
18. **Memory for agents** (8). `memory: project` would give the reviewer or
    QA a committed `MEMORY.md`, but it adds `Edit`/`Write` back and does
    nothing when auto memory is off. Retros and `Team rules` already do this
    job.
19. **A git `pre-push` hook behind the push guard.** The `PreToolUse` push
    guard (`hooks/push_guard.py`) reads command text, so it cannot see a push
    run from inside interpreter code, an unusual wrapper or a plain
    terminal; the automated security reviews kept finding such forms, and
    the guard deliberately stops at catching a cooperative PO's mistakes.
    A `pre-push` hook runs inside git itself and gets the exact refs being
    pushed on stdin, so it could apply the same `## Ask before release`
    list to every push, however it was started. Costs: `.git/hooks/` is not
    shared through git, so `init` would install it (or set
    `core.hooksPath` to a committed folder) and every teammate's clone needs
    it, and `doctor` would check it. A hook cannot show a Claude Code
    permission prompt, so it can only refuse: the user would approve by
    pushing themselves, or by a one-time override such as
    `git push --no-verify`, which the deny list would then need to forbid
    to agents. Only if the guard misses a real push.

## Not recommended

- **Agent teams for the fix loop**: teammates talk to each other, which
  breaks blind review, and teams do not survive `/resume` (4).
- **Notification hooks as a fix for stalls**: they alert, they do not
  answer (6). The allowlist stays the fix.
- **Enforcement hooks** (`PreToolUse` denies): the docs call `if` matching
  best-effort and say enforcement belongs in permission rules (6). The
  project deny list stays the guard rail.
- **Removing the developer/reviewer/QA split** because the unhobbling post
  warns against org-chart roles (9): ours split by context (verifier ≠
  finder), which the other posts support (11, 13, 14).
