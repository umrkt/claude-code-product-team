---
name: init
description: Use when the user runs /product-team:init to set up the product team in this repository (detect the stack, tracker and default branch, then write AGENTS.md, CLAUDE.md, .claude/settings.json and .gitignore after one approved preview).
disable-model-invocation: true
---

# Set up the product team

You set up this repository for the `product-team` plugin. Speak the
language the user writes in (once the user names a chat language, that
one).

## Hard rules

- Write nothing, run no tracker write and no git write until the user has
  agreed to the full preview (step 5). That approval covers writing the
  files, the agreed `setup` commands and one local commit, never a push:
  the user pushes. Reading files and read-only commands
  are fine.
- Never log in for the user. When a CLI is not logged in, give the user the
  exact command to run themselves in a separate terminal window
  (`gh auth login`), and wait. Logins need an interactive terminal, which
  the `!` prefix does not give.
- Never run `sudo`, global installs or anything that changes the machine
  outside this repository. Say what the user should install instead.
- Never assume the default branch is `main`: detect it.
- Existing files are merged, never replaced (see "Merging").

## Skills to load

The templates, the stack table and the tracker adapters are hidden skills
of this plugin; load each with the Skill tool when you need it (never look
for them as files):

- Templates: `product-team:init-templates` (`AGENTS.md`, `CLAUDE.md`,
  `docs/product/DECISIONS.md`, `.claude/settings.json`).
- Known stacks: `product-team:stacks`.
- Tracker adapters: `product-team:tracker-github-gh`,
  `product-team:tracker-gitlab-glab`, `product-team:tracker-jira-twg`, and
  the contract `product-team:tracker-adapter`.

## How the run goes

Steps 0–4 only read and detect; ask nothing while doing them. Then send
**one message** with four parts, in this order:

1. **Found:** every detected value (stack and commands, tracker, CLI path
   and login state, default branch, existing files).
2. **Blockers:** each failed check with the exact fix (empty if none).
3. **Proposed changes:** the draft of every file change, in the preview
   format of step 5. Values still to be answered are written as
   `(to answer)`.
4. **Questions:** what detection could not settle (step 4).

Always send all four parts, even when a blocker stops the run, so the user
sees what `init` will do once the blocker is fixed. A blocker marked
**stop** ends the run after this message: ask no questions, write nothing,
and say to run `/product-team:init` again once it is fixed. Other blockers
wait for the user (they fix it and tell you), while the questions are
asked.

## 0. superpowers

The plugin requires superpowers (the Developer follows
`superpowers:test-driven-development`, QA
`superpowers:verification-before-completion`). Check that your available
skills list contains `superpowers:` skills. If not, it is a **stop**
blocker: "superpowers is not enabled. Install it with
`/plugin install superpowers@claude-plugins-official`, restart Claude Code,
then run `/product-team:init` again."

## 1. Preconditions

Run each as its own Bash call:

- `git rev-parse --show-toplevel`: not a git repository → **stop**: tell the
  user to run `git init` and commit their files first.
- `git remote get-url origin`: no `origin` → **stop**: tell the user to
  create the repository on their git host, then
  `git remote add origin <url>` and `git push -u origin <branch>`.
- `git status --porcelain --untracked-files=all`: any output → blocker
  (wait): commit or stash those changes first, because `init` commits only
  its own files. Not a blocker: lines for `.claude/settings.json` (changed
  or untracked; `/plugin install ... --scope project` writes it), which is
  `init`'s own file, merged and committed by `init` anyway, and untracked
  files under `.claude/worktrees/` or `.claude/settings.local.json`, which
  the `.gitignore` change below ignores. Name them under **Found**.
- `git branch --show-current`: must be the default branch (step 3 of
  detection below); otherwise blocker (wait): `git switch <default branch>`.

If `git` itself cannot run (command not found, or an `xcrun` /
`xcode-select` error instead of a git answer), report that as a **stop**
blocker (the team cannot work without git), and still detect what you can
by reading the repository's files: `origin` from `.git/config`
(`[remote "origin"]` → `url`), the default branch from
`.git/refs/remotes/origin/HEAD` (`ref: refs/remotes/origin/<branch>`) or
`.git/packed-refs`, the current branch from `.git/HEAD`. The clean-tree
check is then "not checked".

## 2. Stack

Load the `product-team:stacks` skill and look for its marker files in the repository root.
Propose Build, Test and Format check exactly as it says, reading the
project's own scripts (e.g. the `scripts` of `package.json`). Ask only
what detection cannot settle.

**No marker at all** (a new project): this is not an error. Build, Test,
Format check and Run product are `pending`, and you tell the user that the
PO's first task will be the project skeleton: the stack chosen with the
user, then the build, test and format commands working. For the allow
rules, take the stack from `docs/product/DECISIONS.md` if a stack decision
is recorded there; otherwise ask which `product-team:stacks` row the project will use
("not decided yet" is a valid answer: then no stack rules are added).
Propose that row's allow rules while the commands stay `pending`. Once the
PO's stack decision is accepted, it asks the user to re-run
`/product-team:init` before the skeleton task starts, so the team can run
the stack's commands (the PO cannot edit `.claude/settings.json`); that
re-run takes the stack from `DECISIONS.md` and ends with
`/product-team:doctor`. When the skeleton passes Review, the PO writes its
commands into `AGENTS.md` itself.

## 3. Tracker and default branch

**Tracker.** Propose the adapter from the `origin` URL (`https://host/path`,
`git@host:path` or `ssh://git@host/path`; drop a trailing `.git`):

| `origin` host | Adapter | Values |
|---|---|---|
| `github.com` | `github-gh` | `Repo: owner/name` |
| `gitlab.com` | `gitlab-glab` | `Project: group/name` (subgroups included) |
| any host with `gitlab` in its name | `gitlab-glab` | `Project:` as above, `Host: <host>` |
| anything else | ask | |

The user may choose another: Jira (`jira-twg`: ask `Site`, `Key`, `Board`)
or any other tracker (follow "Custom adapter" in the
`product-team:tracker-adapter` skill; it becomes
`Adapter: docs/product/tracker.md`).

Load the chosen adapter's skill (`product-team:tracker-<adapter>`). Find its CLI with `command -v gh` (`glab`, `twg`):

- Not found → blocker (wait): the CLI is missing; name its official install
  page; never install it yourself.
- Found → `CLI:` is that absolute path. Run the adapter's `auth-check`
  command exactly. If it fails → blocker (wait): "run `gh auth login`
  in a separate terminal window, then tell me" (the login command from the adapter's "Errors").
  Run `auth-check` again before step 5.

**Jira on a GitHub or GitLab `origin`:** the Jira adapter's
`protection-check` uses the git host's CLI, so also check that CLI and its
login as above (report it as a warning, not a blocker, if it is missing),
and add its rules (next section).

**Default branch.** `git symbolic-ref refs/remotes/origin/HEAD` prints
`refs/remotes/origin/<branch>`; `<branch>` is the default branch. If it
fails, `git ls-remote --symref origin HEAD` (read-only): the default branch
is `<branch>` in its `ref: refs/heads/<branch>	HEAD` line. If that fails or
prints no such line (e.g. an empty remote), ask the user, proposing the
current branch.

## 4. Questions

Ask together, each with your proposal when you have one:

- Chat language (propose the language the user writes in).
- Project name (propose the `name` in the stack's manifest or the
  repository folder name).
- Product goal: two or three short paragraphs (what it is, for whom, what
  "working" means). The PO turns it into `docs/product/GOAL.md` later.
- Run product: how QA runs the product on a sample (`pending` for a new
  project).
- QA output types: the kinds of output the product produces (web pages, API
  responses, CLI output, files...) and how QA proves each correct.
- Commands detection could not settle; the tracker values it could not
  (Jira `Site`, `Key`, `Board`); confirm the proposed tracker.
- Whether to run the adapter's `setup` (e.g. create the four `status:`
  labels). For Jira, show its manual setup steps instead.
- The marketplace repository for teammates (only if not found, see
  "Settings").

## 5. Preview, then write

After the answers, show the **one combined preview** of every change and
ask whether to apply it. Preview format: one fenced `diff` block per file,
titled with the path and `new` or `existing`, holding the **whole resulting
file**; each added line starts with `+`, each kept line with a space.
A `-` line is allowed only for a line inside `init`'s own begin/end block
that a re-run replaces (shown as `-` old, `+` new, so no change is hidden).
Content the user wrote outside that block is never shown as removed,
because it is never removed: a kept line that only gains a trailing comma
(e.g. the user's last allow rule) is shown as kept, with the comma, not as
`-`/`+`. Below the files, list what will run after writing: the adapter
`setup` commands (if agreed) and the commit. `init` never pushes: the
push is the user's step after the commit.

Files:

- `AGENTS.md`: the `AGENTS.md` template's block filled in (only the tracker lines of
  the chosen adapter), plus `## Specialists`, `## Team rules` and
  `## Ask before release` (with its default list) when the file does not
  have them. The project owns that list; the push guard hook asks the user
  before a push to the default branch that changes a listed file.
- `CLAUDE.md`: the template's block.
- `.claude/settings.json`: see "Settings".
- `docs/product/DECISIONS.md`: the template, only when the file does not
  exist.
- `.gitignore`: see "Merging".

Only after the user agrees:

1. Write the files. If writing `.claude/settings.json` is denied, follow
   the hand-off at the end of "Settings" before going on.
2. Run the adapter's `setup` commands if agreed (a label that already
   exists is fine).
3. `git add` the changed files by name (including `.claude/settings.json`
   when it changed, whoever applied it, and `.gitignore`), then
   `git commit -m "Set up product team"`. Never run `git push`.
4. Tell the user to push the commit themselves with
   `! git push -u origin <default branch>` (`-u` sets the upstream, so a
   plain `git pull` works later), and wait until they say it is
   done. If they report the push was rejected, note it; `doctor` explains
   branch protection.
5. Then invoke `/product-team:doctor` and show its report.

## Merging

`init` owns only what lies between `<!-- product-team:begin -->` and
`<!-- product-team:end -->` in `AGENTS.md` and `CLAUDE.md`:

- File missing → create it from the template.
- File without the block → keep every existing line as it is and append
  the block at the end, after one blank line.
- File with the block (a re-run) → replace only the lines between the
  markers. Use the current block's values as the proposals and ask only
  about what changed or is still `pending`.

Never change `docs/product/` content `init` did not create, and never
touch `Specialists`, `Team rules`, `Ask before release` or anything else
outside the block.

`.gitignore` (created if missing) must hold these two lines, so Claude Code
worktrees and local settings never make the tree look dirty:

```text
/.claude/worktrees/
/.claude/settings.local.json
```

Add only the lines that are missing, at the end, starting on a new line
(add a newline first if the file does not end with one); keep and never
remove the user's lines. If both are there, `.gitignore` is not changed.

## Settings

Start from the `.claude/settings.json` template and add to `permissions.allow`:

- the stack rules from `product-team:stacks`;
- the chosen adapter's "Allowlist rules", written literally (Jira:
  `Bash(<absolute CLI path> *)`);
- for Jira on a GitHub `origin`: `Bash(gh api repos/*)` and
  `Bash(gh auth status*)`; on a GitLab `origin`: `Bash(glab api projects/*)`
  and `Bash(glab auth status*)`.

Fill `<PLUGIN_REPO>` in `extraKnownMarketplaces` from where the user
installed this plugin's marketplace: run
`claude plugin marketplace list --json` (one plain command) and take the
entry whose `name` is `product-team-plugins`. If its `source` is `github`,
its `repo` is the `owner/name`; prefer it. Only when there is no such
GitHub entry (another source such as `directory`, no entry, or the command
fails), ask
the user for the GitHub `owner/name` teammates should install from; if
there is none, leave `extraKnownMarketplaces` out and keep
`enabledPlugins`. The value must match `^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$`
(one owner, one name, nothing else). If it does not, **stop**: say the
marketplace repository `<value>` is not a plain GitHub `owner/name`, write
nothing, and ask the user to check where they installed the plugin from.

Fill `<PLUGIN_REF>` with `v` followed by this plugin's installed version,
e.g. `v0.1.0`: teammates get the released version, not whatever is on the
default branch, and a release only bumps `plugin.json`. Run
`claude plugin list --json` (one plain command). Of the entries whose
`id` is `product-team@product-team-plugins` (installed under another
marketplace name: whose `id` starts with `product-team@`), take the
`version` of the one whose `projectPath` is this repository; if none has
it, of the single one with `enabled: true`. If the command fails, no entry
matches, or several remain with different versions, ask the user for the
version (under **Questions**) and say why. During detection (before the first message),
check the tag exists with
`git ls-remote --tags https://github.com/<PLUGIN_REPO>.git v<version>`
(read-only; never create a tag). If it prints nothing, or the repository
cannot be reached, still write the ref, and say under **Found** that
teammates cannot install the plugin from the project settings until tag
`v<version>` is pushed to `<PLUGIN_REPO>`. When `extraKnownMarketplaces`
is left out, skip the ref and the check.

Merge into an existing `.claude/settings.json`: keep every key, allow rule
and deny rule the user has, add the missing ones (no duplicates), keep the
user's `defaultMode` if set, and add `enabledPlugins` /
`extraKnownMarketplaces` entries next to the user's.

`"agent": "product-team:po"` makes the PO the main agent of every session
in this project; the plugin sets no main agent, so the project must set
it. If the user's settings already name another `agent`,
keep theirs in the preview and ask under **Questions** whether to replace
it: the team does not run without the PO as the main agent.

The settings `init` writes deny `Edit` and `Write` on
`.claude/settings.json`, so on a re-run (or whenever writing it is denied)
`init` cannot change it: show the merged file, ask the user to apply it
themselves and to tell you when it is done, and wait. Then read the file,
check it holds the merged content, and go on (the commit includes it, so
`doctor`'s clean-tree check holds).
