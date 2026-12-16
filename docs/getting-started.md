# Getting started: a new project from scratch

This guide takes an empty repository to its first released task. The example
is **Bookshelf**, a small web app to track the books you read, with GitHub
Issues as the tracker and Node as the stack. Replace the names with your own.

Sample messages show what to expect, not exact text: the agents write their
own wording, and your stack and tasks will differ. For the reference, see the
[README](../README.md).

The whole path:

1. [Prepare the repository](#1-prepare-the-repository)
2. [Install the plugins](#2-install-the-plugins)
3. [Run init for the first time](#3-run-init-for-the-first-time)
4. [Agree on the goal and the stack](#4-agree-on-the-goal-and-the-stack)
5. [Run init again for the stack](#5-run-init-again-for-the-stack)
6. [Build and release the skeleton](#6-build-and-release-the-skeleton)
7. [Continue from day to day](#7-continue-from-day-to-day)

Step 5 is the one that is easy to miss. The first `init` cannot know your
stack's commands, because there is no code yet.

## 1. Prepare the repository

You need Claude Code, `git`, `python3` and the GitHub CLI `gh`. In a terminal:

```text
gh auth login
gh repo create bookshelf --private --clone --add-readme
cd bookshelf
git status
```

`git status` should show a clean tree on your default branch. The README
gives the repository a first commit, which the team's work branches start
from. Do not protect the default branch against direct pushes: releases are
pushed straight to it.

For GitLab, Jira or another tracker, see [Trackers](../README.md#trackers).

## 2. Install the plugins

Start Claude Code in the repository (`claude`) and run:

```text
/plugin install superpowers@claude-plugins-official
/plugin marketplace add umrkt/claude-code-product-team
/plugin install product-team@product-team-plugins --scope project
```

Then quit and start Claude Code again in the same folder, so both plugins
load.

**Check:** typing `/product-team:` offers `init`, `doctor` and
`production-line`.

## 3. Run init for the first time

```text
/product-team:init
```

`init` first only reads. It then sends one message with what it found, any
blockers, the proposed changes and its questions. For a new project, answer
along these lines:

| Question | Example answer |
|---|---|
| Chat language | English |
| Project name | Bookshelf |
| Product goal | "A web app where I record the books I read, with a rating and notes. It is for one person. It works when I can add, edit and find a book, and my data is still there after a restart." |
| Stack | "Not decided yet", or Node if you already know |
| Run product | `pending` |
| QA output types | "Web pages: open the page and check what it shows. Saved data: restart the app and read it back." |
| Create the status labels? | Yes |

Build, Test and Format check are recorded as `pending`. That is normal here:
the team fills them in when the first code exists.

`init` shows every file before it writes anything. Read the preview and
approve it. It makes one local commit and asks you to push it:

```text
! git push -u origin main
```

The `!` runs the command yourself, inside the session. Use your own default
branch name if it is not `main`. Tell `init` when the push is done; it then
runs `/product-team:doctor`.

**Check:** the last line of the report is `READY`. `PENDING` lines for the
commands are fine. Each `FAIL` line names its fix; apply it and run
`/product-team:doctor` again.

Now restart Claude Code once more. `init` made the Product Owner (PO) the
main agent of this project, and a new session starts with it.

## 4. Agree on the goal and the stack

Tell the PO what you want:

```text
Let's start. Read the goal in AGENTS.md and set up the first version with me.
```

From here you talk only to the PO. On this first run it:

1. writes `docs/product/GOAL.md` with you, including a measurable bar for the
   first version (MVP);
2. sends the Researcher to look for existing tools and alternatives;
3. creates the backlog as GitHub issues. The first task is the project
   skeleton: build, test and format tooling, and one passing test;
4. proposes a stack, which the Reviewer checks before it is written to
   `docs/product/DECISIONS.md`.

Be concrete about the MVP, because every task is checked against it. "I can
add a book and still see it after restarting the app" can be tested; "easy
to use" cannot.

If you have a preference, say so: "Use Node and SQLite." The PO records a
decision you made yourself without a decision review.

**Check:** `docs/product/GOAL.md` exists, the stack is in
`docs/product/DECISIONS.md`, and the issues are on GitHub. The PO then asks
you to run `init` again and waits.

## 5. Run init again for the stack

```text
/product-team:init
```

This time `init` reads the stack from `DECISIONS.md` and proposes the rules
that let the team run its commands, for example `Bash(npm *)`. Without them,
workers stop on permission prompts.

Agents are not allowed to edit `.claude/settings.json`, so `init` shows you
the merged file. Copy it into `.claude/settings.json` in your editor, save it
and tell `init`. Push the commit when it asks, as in step 3. `doctor` runs
again.

If you already named the stack in step 3, its rules may be in place and there
is little or nothing to change. Run `init` anyway when the PO asks; it
confirms the setup.

**Check:** `doctor` ends with `READY`. The commands are still `pending` until
the skeleton passes Review. Then tell the PO:

```text
init is done, continue production
```

## 6. Build and release the skeleton

Watch the issue's label on GitHub as the task moves:

| Status | What happens |
|---|---|
| To Do (no label) | The Reviewer checks the task itself |
| In Development | The Developer builds it on a feature branch |
| Review | The Reviewer checks the code; after a pass, the PO writes the real commands into `AGENTS.md` |
| QA | QA runs the build, the tests and the product |
| Waiting For Release | The PO merges, tests and pushes, or asks you first |
| Done (closed) | The change is on your default branch |

A task may go back from Review or QA to In Development. That is the process
working; the PO asks you if it still fails after five fix rounds.

### Your first release question

Expect the skeleton to stop at `Waiting For Release`. It usually adds a
dependency file such as `package.json`, which is on the default
`Ask before release` list. **This is not an error.** You are asked twice:

1. The PO asks, in its report and on the issue, something like:

   ```text
   Question for the user: release #1? High risk: adds package.json; files: package.json
   ```

   Look at the change, then answer "yes, release #1", or "no" with the
   reason. A no sends the task back to the Developer with your reason.

2. After your yes, the PO merges and tests, and Claude Code shows a
   permission prompt for `git push`. Approve it. If you decline, the merge is
   undone and the task keeps waiting.

You can change which files ask; see
[Risky releases wait for you](../README.md#risky-releases-wait-for-you).

**Check:** the issue is closed, the merge is on GitHub, and `AGENTS.md` has
real Build, Test and Format check commands. Run `/product-team:doctor` once
more: those commands should now be `PASS` instead of `PENDING`.

The next task is the first real product feature. Once it reaches `Done`, the
whole setup is proven.

## 7. Continue from day to day

| You want to | Say |
|---|---|
| Keep going, also in a new session | "continue production" |
| See where things stand | "give me a status report" |
| Add work | "Add a task: export my books as CSV" |
| Set a rule for the team | "From now on, every page must work on a phone" |
| Answer a waiting question | Answer in chat, or comment on the issue and say "continue production" |

You can close Claude Code between sessions: the state is in GitHub Issues and
git. Every 15 finished tasks the PO holds a short retro with you before
starting new work.

## If you get stuck

| What you see | What to do |
|---|---|
| The PO only tells you to run `init` | `AGENTS.md` has no product-team block; go back to step 3 |
| The session does not act as the PO | Restart Claude Code; then check `main agent` in `/product-team:doctor` |
| A worker seems to hang | Look for a permission prompt in your session; run `/product-team:doctor` to find a missing rule |
| `doctor` fails `branch protection` | Allow your account to push to the default branch |
| Nothing is running | Ask for a status report; a task may be waiting for your answer |

More cases are in [Troubleshooting](../README.md#troubleshooting). Before
leaving the team to work unattended, read [Security](../README.md#security).
