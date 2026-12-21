# Claude Code product team

A Claude Code plugin that turns a repository into a small software team of
Claude Code agents. It is built only from native Claude Code features: a main
agent, four subagents, a few skills and some Markdown rule files. No custom
control code and no state database; one small hook asks you before a risky
release.

You act as CEO/CTO. You talk only to the **Product Owner (PO)**. You say
"continue production" or "give me a status report", and you follow the work
on your issue tracker's board.

| Role | Runs as | Does |
|---|---|---|
| PO | the main session | talks to you, owns the goal document and the backlog, runs the production line (it is also the engineering manager), merges and pushes |
| Developer | subagent in its own git worktree | implements one task on a feature branch, test first |
| Reviewer | subagent with no Edit or Write tool; Bash only for git reads, by instruction | fresh review of the diff against the acceptance criteria; also reviews the PO's tasks and decisions |
| QA | subagent with no Edit or Write tool | fresh verification: build, tests, and running the product on real samples |
| Researcher | subagent with no Edit or Write tool; read-only by instruction | gathers evidence before the PO adopts an external tool, library, service or approach; never decides |

No worker has the Agent tool, so only the PO dispatches. Workers run in the
background; their permission prompts appear in your session, named after
the worker.

The tracker and git are the only state. Nothing is kept anywhere else, so
any new session can pick up where the last one stopped.

This setup grew out of a real project, where it took dozens of tasks from
backlog to the default branch. The rules in it come from what went wrong
along the way; see [docs/lessons.md](docs/lessons.md).

**New here?** [Getting started](docs/getting-started.md) walks you through a
new project, from an empty repository to the first released task.

## How a task moves

Every task moves through six statuses:
**To Do → In Development → Review → QA → Waiting For Release → Done**.

```mermaid
flowchart TD
    you(["You: CEO/CTO"])

    subgraph po_lane["PO (main session)"]
        todo["To Do"]
        concern["Fix the criteria, or ask you"]
        decide["Decision"]
        decisions["DECISIONS.md"]
        release["Waiting For Release: merge, test, push"]
        done["Done"]
    end

    subgraph researcher_lane["Researcher (read-only)"]
        research["Evidence: RECOMMEND, RECOMMEND_NARROW_USE or DO_NOT_RECOMMEND"]
    end

    subgraph developer_lane["Developer (own worktree)"]
        dev["In Development"]
    end

    subgraph reviewer_lane["Reviewer (read-only)"]
        taskreview["Task review"]
        review["Review (+ Review specialists)"]
        decisionreview["Decision review"]
    end

    subgraph qa_lane["QA"]
        qa["QA (+ QA specialists)"]
    end

    you -->|"goal, continue production"| todo
    todo --> taskreview
    taskreview -->|"CHANGES_REQUESTED: PO revises; after 2 rounds, you"| todo
    taskreview -->|PASS| dev
    dev -->|DONE| review
    review -->|"CHANGES_REQUESTED: fix round n/5"| dev
    review -->|"all PASS"| qa
    qa -->|"FAIL: fix round n/5"| dev
    qa -->|"all PASS"| release
    release -->|"high risk: waits for your yes"| you
    release -->|"you say no: fix round n/5"| dev
    release -->|"branch moved past the verified commit"| review
    release -->|"pushed to the default branch"| done

    review -.->|CRITERIA_CONCERNS| concern
    qa -.->|CRITERIA_CONCERNS| concern
    concern -.->|"criteria changed: new task review, then the stage that raised it again (status unchanged)"| taskreview
    concern -.->|"question for you; the task waits"| you

    research -->|"evidence before adopting anything external"| decide
    decide --> decisionreview
    decisionreview -->|ACCEPT| decisions
    decisionreview -->|"OBJECT: question for you"| you
```

Solid arrows are status moves and verdicts; dotted arrows are criteria
concerns. A task still failing Review or QA after its fifth fix round is not
sent back again: the PO stops and asks you. The PO's own work is checked too:

- **Task review.** No task leaves `To Do` until the Reviewer has checked it
  blind: criteria are checkable, the task serves the goal, there is a
  negative path, the risk call is right. After two failed rounds the task
  goes to you.
- **Decision review.** Before a product or architecture decision goes into
  `docs/product/DECISIONS.md`, the Reviewer answers `ACCEPT` or `OBJECT`. An
  objection comes to you as a question; tasks that depend on it wait.
- **Criteria concerns.** Reviewer and QA report criteria that contradict the
  goal or cannot be checked. The PO may not dismiss them: it fixes the
  criteria (and the task is reviewed again) or asks you. These rounds do not
  count toward the five fix rounds.
- **Researcher.** On the first run, and before adopting anything external,
  the PO asks the Researcher for evidence. Its result goes into the decision
  review; if the PO decides against it, the decision says why.

### Risky releases wait for you

Low-risk tasks are released without asking. A task is high risk when the
Reviewer rates it `RISK: high`, or when it changes a file that matches a
pattern in the `## Ask before release` section of `AGENTS.md`.

- A high-risk task stays in `Waiting For Release` with a
  `Question for the user: release <KEY>?` comment, and other work goes on.
  Answer in chat or on the task. Yes releases it; no sends it back to
  `In Development` with your reason, which counts as a fix round.
- The plugin's push guard hook also shows you a permission prompt when a push
  to the default branch changes a listed file or the list itself, even after
  your yes.
- Only the commit that both the Reviewer and QA checked is released. If the
  branch has moved since, the task goes back to `Review`.

The list belongs to your project. `init` adds a default one (migrations,
authentication, permissions, CI, deployment, dependency manifests,
`.claude/`); edit it to fit, one pattern per line. `*` matches any
characters, `/` included, so `.github/*` also matches
`.github/workflows/ci.yml`. The hook reads the list from `origin`, so a
change to it counts once it is pushed.

## Requirements

- [Claude Code](https://docs.claude.com/en/docs/claude-code) with plugins,
  subagents and git worktrees.
- A git repository with an `origin` remote. An empty repository works.
- The [superpowers](https://github.com/obra/superpowers) plugin (required).
  The Developer follows its `test-driven-development` skill, and QA
  `verification-before-completion`.
- An issue tracker with a command-line client you have logged in to (see
  [Trackers](#trackers)).
- The default branch must accept a direct push from you: releases are a
  local `--no-ff` merge pushed straight to it, not a pull request.
- `python3` on the `PATH`: the push guard hook runs with it (see
  [Risky releases wait for you](#risky-releases-wait-for-you)).
- Agent teams left off (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` unset). With
  teams on, Claude Code can launch a named worker as a teammate, which does
  not get its preloaded skills and can message the other workers.

## Install

Run these inside Claude Code, in your project's repository.

1. Install superpowers first:

   ```text
   /plugin install superpowers@claude-plugins-official
   ```

2. Add this marketplace and install the plugin **at project scope**:

   ```text
   /plugin marketplace add umrkt/claude-code-product-team
   /plugin install product-team@product-team-plugins --scope project
   ```

   Installing from a fork: use its `owner/repo` in `marketplace add`;
   `init` then points teammates at that fork.

3. Restart Claude Code in the repository.

Install at project scope. The plugin itself does not change your sessions:
the PO becomes the main agent only where the project's
`.claude/settings.json` says `"agent": "product-team:po"`, which `init`
writes. For one session elsewhere, run `claude --agent product-team:po`. If
the PO starts in a repository that was never set up with `init`, it does
nothing but tell you to run `/product-team:init`.

## Set up: `/product-team:init`

```text
/product-team:init
```

The setup wizard runs in the chat. It:

1. checks preconditions: superpowers enabled, a git repository with an
   `origin` remote, a clean tree, on the default branch (detected, never
   assumed to be `main`);
2. detects your stack and proposes build, test and format-check commands; in
   an empty repository they are recorded as `pending`, and it asks which
   stack you will use (or reads it from `docs/product/DECISIONS.md`) to
   propose that stack's allow rules;
3. proposes the tracker from your `origin` remote, checks its CLI and login,
   and offers to create the status labels;
4. asks your chat language and a short product goal;
5. shows every change and asks before writing `AGENTS.md`, `CLAUDE.md`,
   `.claude/settings.json` and `docs/product/DECISIONS.md`. Existing files
   are merged, never replaced: `init` owns only the block between
   `<!-- product-team:begin -->` and `<!-- product-team:end -->`, and keeps
   every allow and deny rule you already have. `AGENTS.md` also gets empty
   `Specialists` and `Team rules` sections and a default
   `Ask before release` list. `init` also adds
   `/.claude/worktrees/` and `/.claude/settings.local.json` to `.gitignore`,
   so Claude Code worktrees never make the tree look dirty;
6. commits its files in one local commit. **It never pushes.** It asks you
   to push the commit yourself and waits:

   ```text
   ! git push -u origin <default branch>
   ```

7. then runs `/product-team:doctor`.

`.claude/settings.json` makes the PO the main agent
(`"agent": "product-team:po"`). It also enables the plugin and names its marketplace,
pinned to the plugin's released version (`v<version>`), so teammates who
clone the repository are offered the same plugin.

Re-running `init` updates its own block and adds whatever is missing, such as
an `Ask before release` list in a project set up before 0.2.0. It never
changes existing `Specialists`, `Team rules` and `Ask before release`
sections of `AGENTS.md` or content in `docs/product/` it did not create. It
cannot edit `.claude/settings.json` past its own deny rules; it shows you the
change and you apply it.

## Check: `/product-team:doctor`

```text
/product-team:doctor
```

A read-only check. One line per check, `PASS`, `FAIL` or `PENDING`, each
failure with its fix, then `READY` or `NOT READY`. It checks git (origin,
clean tree, default branch in sync), the tracker (CLI, login, statuses or
labels, reachability), the build and test commands, that every command the
team runs matches an allow rule and no deny rule, that the plugin and
superpowers are enabled, that the default branch is not protected against a
direct push, and the release gate (`AGENTS.md` has an `Ask before release`
list and `python3` runs). Commands still `pending` are reported as pending,
not failed. Run it whenever something looks wrong.

## First session

Start Claude Code in the repository and tell the PO your goal. On its first
run it:

1. writes `docs/product/GOAL.md` with you, including a measurable MVP bar;
2. asks the Researcher for open-source tools and alternatives, and
   summarises the evidence in the goal document;
3. creates the backlog (in an empty repository the first task is the project
   skeleton; once the stack decision is accepted, the PO asks you to run
   `/product-team:init` again before the skeleton starts, so the stack's
   allow rules are in place; the PO records the skeleton's commands itself
   when it passes Review);
4. takes the first real task through all six statuses. If it does not reach
   `Done`, the setup is not working yet.

## Daily commands

- "continue production" (or "continue where you left off"): the PO
  reconciles the tracker with git, picks the next batch and runs it.
- "give me a status report": finished, in progress, next, blockers,
  decisions, objected decisions and open questions.

The same requests in your chat language work too. Questions the PO cannot
decide are posted on the task as `Question for the user:` comments and
collected in the next report.

## Trackers

| Tracker | Adapter | CLI | Statuses |
|---|---|---|---|
| GitHub Issues (default for a github.com `origin`) | `github-gh` | `gh` | `status:*` labels; closed = `Done` |
| GitLab Issues (gitlab.com or a self-hosted GitLab) | `gitlab-glab` | `glab` | `status:*` labels; closed = `Done` |
| Jira | `jira-twg` | Atlassian's `twg` | six real statuses, any-to-any transitions, created by you |

You log the CLI in yourself (`gh auth login`, in a separate terminal window); no agent ever logs in.

**Another tracker.** Choose it in `init`. The PO reads that CLI's `--help`,
fills in the adapter contract
([skills/tracker-adapter/SKILL.md](skills/tracker-adapter/SKILL.md)) in `docs/product/tracker.md`, and shows it to you. It is used only after you
approve it; `doctor` then checks it like a built-in one. The team never
improvises tracker commands at run time: unwritten commands do not match the
allowlist and workers stall on prompts you never see.

## Specialists

You can add your own checkers that run at `Review` or `QA` next to the
Reviewer or QA, for example a security reviewer that runs only when
authentication code changed: one agent file in `.claude/agents/` and one
line in the `Specialists` section of `AGENTS.md`. Their failures count
toward the five fix rounds, and a task leaves the stage only when all of
them pass. See [docs/specialists.md](docs/specialists.md), which has a
complete example to copy.

## Core rules (short)

- The agent that did the work never verifies it, the PO included. Reviewer
  and QA get a **blind hand-off**: acceptance criteria, branch and worktree,
  but never the Developer's own claims.
- **Plan first** for risky tasks: the Developer hands back a plan with no
  code, the Reviewer reviews the plan, then the Developer implements.
- At most **five fix rounds** per task and **five distinct approaches** per
  problem; then the PO stops and asks you.
- Tasks whose likely files overlap **never run at the same time**, not even
  a plan beside an implementation. Up to three non-overlapping tasks run in
  parallel.
- One plain command per Bash call, so the permission allowlist matches and
  nobody waits on a prompt you never saw.
- A **retro** every 15 finished tasks. No new task starts while one is due.
- Never fabricate expected results: derive them from the source.
- Chat is not state: rules and decisions you state in chat are written down
  at once (`DECISIONS.md`, the task, or `Team rules` in `AGENTS.md`).

## Troubleshooting

- **Permission prompts, or a worker that runs very long.** A background
  worker's prompt appears in your session, but if nobody is watching, the
  worker just waits and looks slow; the PO flags workers over 45 minutes in
  its report. Choosing "don't ask again" writes to
  `.claude/settings.local.json` on your machine only; teammates still get
  the prompt. Run `/product-team:doctor`
  to find commands that match no allow rule. Add the rule to
  `.claude/settings.json` yourself (agents cannot edit it), or re-run
  `/product-team:init` after the stack changed.
- **Tracker login.** `doctor` or `init` fails the auth check: run the login
  command it prints yourself in a separate terminal window (`gh auth login`,
  `glab auth login`, or `<twg path> login --force`), then run `doctor` again.
- **Protected default branch.** Releases push the merge straight to the
  default branch. If it requires pull requests or blocks your push, `doctor`
  fails the branch-protection check. Allow your account to push or remove
  that rule; a pull-request release flow is not supported.
- **A push asks for permission.** The push guard found a listed file, or a
  change to the list itself, in a push to the default branch, or could not
  tell what the command pushes. Approve it to release. If you decline, the PO undoes its local merge and
  the task stays in `Waiting For Release`.
- **The PO says to run `init`.** The repository has no `product-team` block
  in `AGENTS.md`. Run `/product-team:init`, or disable the plugin for this
  project.
- **Tasks wait although nothing runs.** Tasks with overlapping likely files
  run one at a time on purpose; the next starts after the earlier one is
  released. Tasks also wait on an objected decision or an unanswered
  `Question for the user:` comment; the status report lists both.
- **Tests fail only in a worker's worktree.** Each Developer dispatch gets a
  fresh git worktree, which has no git-ignored files such as `.env`. List
  the files the build needs in a `.worktreeinclude` file at the repository
  root (`.gitignore` syntax) and Claude Code copies them into new
  worktrees. A rule added to `CLAUDE.md` or `.claude/rules/` on a feature
  branch does not reach workers until it is on the default branch.
- **Teammates cannot install the plugin.** The project settings pin the
  marketplace to tag `v<version>`. The tag must exist on the plugin's
  repository (see [Releasing a new version](#releasing-a-new-version)).

## Security

The team runs unattended, so the `.claude/settings.json` that `init` writes
allows whole programs (`git`, `python3`, your tracker CLI, and your stack's
tools such as `npm`, `cargo` or `make`). An agent that may run `python3` or
your build tool can run any code it writes. The deny list
(force-push, `sudo`, `git config`, editing the settings files, `.mcp.json`
and your user Claude config) is a guard rail against mistakes, not a
security boundary: prefix rules cannot stop a determined interpreter, and
git's global options (`git -C dir config ...`) slip past prefix denies. The
PO is meant to edit `AGENTS.md` and `docs/product/` (team rules, decisions,
retro actions), so those stay writable; enforce anything stricter from
managed settings or a `PreToolUse` hook, not from this agent-visible file.

The push guard is a guard rail too: it reads the Bash command before it
runs, so a push hidden inside a script can get past it.

`init` sets no permission mode, because Claude Code ignores
`"defaultMode": "auto"` in a project's settings. Sessions you start in a
terminal open in auto mode by default (Claude Code 2.1.283 or later) unless
your own settings say otherwise; the mode is shown below the prompt, and
`Shift+Tab` changes it. To set it yourself, put `permissions.defaultMode` in
`~/.claude/settings.json`. `claude -p` runs start in `default` mode; pass
`--permission-mode auto` there. A `"defaultMode": "auto"` line that an earlier
version wrote into your project does nothing, and you can delete it.

- Run the team only on repositories and machines where that is acceptable,
  ideally inside Claude Code's sandbox, a container or a VM without
  personal credentials.
- Narrow the allow list where you can: specific make targets
  (`Bash(make test)`), specific scripts, specific git subcommands, and
  `WebFetch(domain:...)` for the sites you need.
- Treat downloaded samples as untrusted: agents read them, never run their
  code. Run Python that reads them with `python3 -I`.
- Keep the agent's git and tracker credentials scoped to this one project.

## What is in here

```text
.claude-plugin/
  plugin.json                plugin name and version
  marketplace.json           marketplace product-team-plugins, one entry
agents/                      po, developer, reviewer, qa, researcher
hooks/                       push guard: asks you before a risky release
tests/                       the push guard's unittest tests
skills/
  init/                      /product-team:init setup wizard
  init-templates/            files init writes (AGENTS.md, CLAUDE.md, DECISIONS.md, settings)
  stacks/                    known stacks: commands and allow rules
  doctor/                    /product-team:doctor read-only check
  production-line/           flow and stop rules (the PO's entry skill)
  resume/ run-task/ release/ status-report/ retro/
                             production-line steps, loaded when reached
  qa-checks/                 what QA checks, preloaded into QA
  team-rules/                shared working agreement, preloaded into the workers
  tracker-adapter/           tracker adapter contract
  tracker-github-gh/ tracker-gitlab-glab/ tracker-jira-twg/
                             the GitHub, GitLab and Jira adapters
docs/
  getting-started.md         tutorial: a new project from scratch
  design.md                  why it is built this way
  lessons.md                 rules learned in production
  specialists.md             adding your own Review or QA checkers
  claude-code-notes.md       what the Claude Code docs imply; improvement backlog
evals/                       claude plugin eval cases
.claude/CLAUDE.md            instructions for working on the plugin itself
```

Every skill except `init`, `doctor` and `production-line` is hidden
(`user-invocable: false`, not in the `/` menu) and loaded by agents with
the Skill tool or a `skills:` preload, so nothing depends on reading
files under the plugin's install folder (which
`permissions.blockReadsOutsideWorkingDirectories` refuses).

The plugin owns the agents, skills and adapters; they upgrade with it. The
project owns what `init` writes (`AGENTS.md`, `CLAUDE.md`,
`.claude/settings.json`, `docs/product/`) and everything the team adds
later.

## Developing the plugin

Behavior lives in prompts, so most tests are `claude plugin eval` cases in
`evals/`. The push guard hook has `unittest` tests in `tests/`
(`python3 -I -m unittest discover -s tests`). Validate with
`claude plugin validate . --strict` and run the cases a change touches; see
[.claude/CLAUDE.md](.claude/CLAUDE.md) for the commands and the rules for
writing prompts. Planned improvements, each tied to the Claude
Code doc or blog post it comes from, are in
[docs/claude-code-notes.md](docs/claude-code-notes.md).

## Releasing a new version

For plugin maintainers. Projects pin the marketplace to the tag `v<version>`,
where `init` takes `<version>` from the installed plugin
(`claude plugin list --json`), which comes from `.claude-plugin/plugin.json`.

1. Bump `version` in `.claude-plugin/plugin.json`.
2. Commit it.
3. Create the tag: `git tag v<version>`.
4. Push the commit and the tag: `git push origin <default branch>` and
   `git push origin v<version>`.

Until the tag is on the remote, teammates' installs from the project
settings fail.

A maintainer's own `/plugin marketplace add` follows the default branch, so
you get changes before they are tagged; teammates installing from the
project settings get the tag. To move an existing project to a new version:
update the marketplace (`/plugin marketplace update product-team-plugins`),
re-run `/product-team:init`, apply the settings change it shows you (the new
`ref`), and push its commit.

## License

MIT. See [LICENSE](LICENSE).
