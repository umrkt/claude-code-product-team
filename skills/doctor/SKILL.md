---
name: doctor
description: Use when the user runs /product-team:doctor, or when /product-team:init has finished, to check read-only that this repository's product-team setup works (git, tracker, commands, allowlist, plugins, branch protection) and report each check with its fix.
---

# Check the product-team setup

You check that this repository is ready for the product team and report
what is not, with the exact fix. Speak the chat language from `AGENTS.md`
(the language the user writes in when it is missing).

## Hard rules

- **Read-only.** Write, create or edit no file. Run no tracker write
  (no create, edit, comment, label or `setup` command) and no git write
  (no `commit`, `add`, `switch`, `checkout`, `fetch`, `pull`, `push`,
  `config`...). Only the read-only commands below.
- Never log in and never install anything for the user. When a CLI is
  missing or not logged in, the fix tells the user what to install or the
  exact command to run themselves. A login (`gh auth login`) goes in a
  separate terminal window, because not every login works with the `!`
  prefix: `twg login` refuses it.
- One plain command per Bash call: no `&&`, `;`, pipes, `$(...)`,
  redirection or shell variables, so each call matches the allowlist.
- Never assume the default branch is `main`: use `Default branch:` from
  `AGENTS.md`.
- Run every check, even after a failure, so the user sees everything that
  needs fixing in one report.

## Skills to load

The tracker adapters and the stack table are hidden skills of this plugin;
load them with the Skill tool (never look for them as files):

- Tracker adapters: `product-team:tracker-github-gh`,
  `product-team:tracker-gitlab-glab`, `product-team:tracker-jira-twg`
  (`Adapter: github-gh` → `product-team:tracker-github-gh`).
- Known stacks (allow rules per stack): `product-team:stacks`.

## 0. Is the project set up?

Read `AGENTS.md`. If it does not exist or has no
`<!-- product-team:begin -->` line, check nothing else: say the project is
not set up for the product team, tell the user to run `/product-team:init`,
and end with `NOT READY`.

Otherwise take from the block: `Default branch`, the `Tracker` lines, the
`Commands`. Load the adapter `Adapter:` names (a built-in one as its skill from
"Skills to load", or read the project's `docs/product/tracker.md`) and read
`.claude/settings.json`.

## Checks, in this order

### 1. git

Run each as its own Bash call:

- `git rev-parse --show-toplevel`: a git repository.
- `git remote get-url origin`: `origin` exists.
- `git status --porcelain`: no output (clean tree). Fix: commit or stash
  the listed changes.
- `git check-ignore -q .claude/worktrees/x`: exit 0 (Claude Code worktrees
  are ignored, so they never make the tree dirty). Exit 1 → `FAIL —
  worktrees ignored — .gitignore does not ignore /.claude/worktrees/; run
  /product-team:init again`.
- `git branch --show-current`: is the default branch. Fix:
  `git switch <default branch>`.
- `git rev-parse <default branch>` and `git rev-parse origin/<default branch>`:
  the same commit. If not, count both sides with
  `git rev-list --count origin/<default branch>..<default branch>` (ahead)
  and `git rev-list --count <default branch>..origin/<default branch>`
  (behind). Fix: only ahead → "run `! git push origin <default branch>`";
  only behind → "run `! git pull --ff-only origin <default branch>`"; both (diverged) → "local and
  `origin` have diverged; reconcile them yourself" (no command). Do not
  fetch.

If `git` itself cannot run (command not found, or an `xcrun` /
`xcode-select` error), report one `FAIL — git — git cannot run here:
<error>; install the command-line developer tools or fix git, then run
/product-team:doctor again`, and still read `.git/config` (`[remote
"origin"]`) and `.git/HEAD` to report `origin` and the current branch.

### 2. Tracker

- **CLI found.** The `CLI:` path from `AGENTS.md`: `ls -l <CLI>`. Missing →
  `FAIL — tracker CLI — <CLI> not found; install <tool> (<official install
  page>) or correct the CLI: line in AGENTS.md`. Then mark the other
  tracker checks `FAIL — ... — not checked: CLI missing` and go on.
- **Auth.** Run the adapter's `auth-check` exactly as the adapter writes
  it; replace `<CLI>` with the `CLI:` path only where the adapter uses
  `<CLI>` (the `gh` and `glab` auth-checks are bare and must stay so, to
  match their allow rules).
  Fails → `FAIL — tracker login — run ! <login command from the adapter's
  "Errors"> yourself, then run /product-team:doctor again`.
- **Project reachable and statuses exist**, read-only:
  - `github-gh`: `gh label list --repo <Repo> --search status: --limit 100`.
    It answering proves the repo is reachable; the four `status:` labels
    of the adapter's `setup` table must be listed. Missing → name them; fix:
    run `/product-team:init` again and agree to `setup`.
  - `gitlab-glab`: `glab label list -R <Project> --per-page 100`
    (`-R https://<Host>/<Project>` for self-managed), same rule.
  - `jira-twg`: `<CLI> jira workitem query --site <Site> --jql 'project = <Key> ORDER BY rank ASC' --fields summary,status --limit 1`
    proves the project is reachable. If it returns a work item, run the
    adapter's `move` command without `--transition-id` on it: all six
    statuses must be offered. With no work item yet: `PENDING — tracker
    statuses — checked at the first task; follow the adapter's "Setup"`.
  - `docs/product/tracker.md`: its `auth-check` and its `list-open`.

### 3. Commands

For `Build`, `Test` and `Format check` from `AGENTS.md`, each its own check:

- `pending` → `PENDING — <name> command — not set yet; the PO fills it in
  when the project skeleton passes Review, then run /product-team:doctor
  again`. A pending command is never `FAIL`.
- Otherwise run it exactly as written. Build and Test: exit 0 → `PASS`,
  non-zero → `FAIL` with the first error line.
- Format check must report nothing: exit 0 **and** no output → `PASS`.
  A non-zero exit or any listed file (e.g. `gofmt -l .` prints files and
  exits 0) → `FAIL` naming the files ("format the files, commit").
- `Run product` is a description for QA; do not run it. `pending` is
  reported as `PENDING`, anything else is not checked.

### 4. Allowlist

Read `permissions.allow` and `permissions.deny` of `.claude/settings.json`.
Matching:

- `Bash(<prefix> *)` and `Bash(<prefix>:*)` match `<prefix>` followed by a
  space and anything (`Bash(npm *)` covers `npm test`, not `npmx`);
  `Bash(<prefix>*)` matches any command starting with `<prefix>`.
- A rule without `*` matches only that exact command; a bare `Bash` allow
  matches every command.
- A command with `&&`, `;` or `|` matches only if each part matches on its
  own.

- **Adapter rules:** every rule in the adapter's "Allowlist rules" is in
  `allow`, written literally (`<CLI>` as the absolute path). Jira on a
  GitHub `origin` also needs `Bash(gh api repos/*)` and
  `Bash(gh auth status*)`; on a GitLab `origin`, `Bash(glab api projects/*)`
  and `Bash(glab auth status*)`.
- **Commands:** every non-`pending` Build, Test and Format check command
  matches an allow rule and no deny rule.
- A missing rule is one line per command:
  `FAIL — allowlist: <name> command — <command> matches no allow rule; add
  Bash(<tool> *) to permissions.allow in .claude/settings.json` (take the
  rule from the stack's row in `product-team:stacks`, e.g. `Bash(npm *)`). Settings
  edits are denied to agents: the user applies it, or re-runs
  `/product-team:init`, which shows the merged file.
- A command matching a deny rule: `FAIL` naming the command and the rule.

### 5. Plugins

- **product-team at project scope:** `.claude/settings.json` has
  `"enabledPlugins": { "product-team@product-team-plugins": true }`. Fix:
  `/plugin install product-team@product-team-plugins --scope project`.
- **main agent:** `.claude/settings.json` has `"agent": "product-team:po"`.
  If not: `FAIL — main agent — .claude/settings.json does not set "agent":
  "product-team:po" (the plugin sets no main agent); add it
  yourself or re-run /product-team:init. If you start sessions with claude
  --agent product-team:po or set it in .claude/settings.local.json, keep doing
  so; teammates still need it in .claude/settings.json`.
- **superpowers:** your available skills list contains `superpowers:`
  skills. If not: `FAIL — superpowers — not enabled; install it with
  /plugin install superpowers@claude-plugins-official and restart Claude
  Code`.

### 6. Branch protection

Releases are a direct push to the default branch, so it must accept one.
Run the adapter's `protection-check` for the default branch (Jira: the git
host's, as its adapter says) and read the answer as the adapter says.

- Protected → `FAIL — branch protection — <default branch> rejects a direct
  push (<rule>); the release pushes to it directly, so allow your account
  to push or remove that rule`.
- Cannot tell (no permission to read it, host CLI missing or not logged
  in) → `PENDING — branch protection — could not check (<why>); make sure
  <default branch> accepts a direct push from you`.

### 7. Release gate

A high-risk task waits for the user's yes, and the plugin's push guard hook
asks before a push to the default branch that changes a file on the list in
`AGENTS.md`. Read `AGENTS.md` in the working tree:

- No `## Ask before release` section, or no `- <pattern>` line in it →
  `FAIL — release gate — AGENTS.md has no "## Ask before release" list with
  at least one pattern; re-run /product-team:init`.
- `python3 --version` fails → `FAIL — release gate — python3 not found;
  the push guard hook runs with it, so install Python 3`.

### 8. Pending

Every `PENDING` line above stays pending; it does not make the setup fail.

## Report

One line per check, in the order above, exactly this shape:

```text
PASS — <check> — 
FAIL — <check> — <exact fix>
PENDING — <check> — <what is left and when>
```

Use these check names: `git repository`, `origin`, `clean tree`,
`worktrees ignored`, `on default branch`, `default branch pushed`, `tracker CLI`,
`tracker login`, `tracker project`, `tracker statuses`, `Build command`,
`Test command`, `Format check command`, `Run product`,
`allowlist: tracker`, `allowlist: <name> command`, `product-team plugin`,
`main agent`, `superpowers`, `branch protection`, `release gate`.

The last line is exactly `READY` when no line is `FAIL` (`PENDING` lines
are allowed), otherwise `NOT READY`. Nothing comes after it.
