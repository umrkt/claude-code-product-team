---
name: tracker-jira-twg
description: 'Use when the project tracker is Jira (Adapter: jira-twg in AGENTS.md) and a tracker operation must run: the exact twg command per operation and its error handling.'
user-invocable: false
---

# Jira via twg

Follows the `product-team:tracker-adapter` skill (command rules, task content, comment prefixes). Values
come from the `Tracker` section of `AGENTS.md`: `<CLI>` is `CLI:` (absolute
path of `twg`), `<Site>` is `Site:`, `<Key>` is the project key `Key:`,
`<Board>` is `Board:`. `<ISSUE>` is one work item key such as `ACME-12`.
Write each command literally on one line.

## Commands

```text
auth-check:       <CLI> whoami --site <Site>
list-open:        <CLI> jira workitem query --site <Site> --jql 'project = <Key> AND status != Done ORDER BY rank ASC' --fields summary,status,issuelinks --limit 100
read:             <CLI> jira workitem get <ISSUE> --comments --site <Site>
move:             <CLI> jira workitem transition --id <ISSUE> --transition-id '<status name>' --site <Site>
comment:          <CLI> jira workitem comment create --issue-id <ISSUE> --body '<one-line html>' --site <Site>
create:           <CLI> jira workitem create --site <Site> --space <Key> --type Task --summary '<summary>' --description '<one-line html>'
edit:             <CLI> jira workitem update --id <ISSUE> --description '<one-line html>' --site <Site>
mark-blocked-by:  <CLI> jira workitem link workitem --id <BLOCKER> --target-id <BLOCKED> --link-type-id 'Blocks' --site <Site>
close:            (none: moving to Done closes the work item)
setup:            (manual, see "Setup")
protection-check: (not in Jira, see below)
```

`move`: `<status name>` is the target status exactly as in "Status
mapping". To see the transitions Jira offers, run the same command without
`--transition-id` (read-only).

`protection-check`: Jira does not know the git host. Look at the `origin`
remote (`git remote get-url origin`): on github.com run the
`protection-check` from the `product-team:tracker-github-gh` skill, on a
GitLab host the one from `product-team:tracker-gitlab-glab`, if that CLI is installed and logged in. Otherwise ask the
user whether the default branch accepts a direct push. (`git push
--dry-run` cannot tell: it never sends the update, so the server's
protection rules never run.)

## Status mapping

Six real statuses on the board, names exactly: `To Do`, `In Development`,
`Review`, `QA`, `Waiting For Release`, `Done`. Any status can move to any
status.

## Ordering

Board order is Jira rank (`ORDER BY rank ASC`), as shown on board
`<Board>`.

## Blocked-by

Jira `Blocks` links: the blocker `blocks` the blocked task. `read` and
`list-open` show them under `issuelinks`; a task is blocked while any
`is blocked by` work item is not `Done`.

## Key form

- Commit key: `ACME-12` (release merge `ACME-12: Add login form`;
  `git log --grep '^ACME-12: '`).
- Branch key: `ACME-12` (`feature/ACME-12-login-form`).

## Setup

Nothing is created through the CLI. The user does this by hand, once, in
the Jira project `<Key>` (a team-managed project):

1. Project settings → Work types → Task → Workflow (or the board's
   column settings).
2. Make the statuses `To Do`, `In Development`, `Review`, `QA`,
   `Waiting For Release` and `Done` (`Done` in the Done category), each its
   own board column.
3. Turn on "Allow any status to transition to this one" for every status.
4. Save, then check with the `move` command's read-only form on one work
   item that all six are offered.

## Allowlist rules

```text
Bash(<CLI> *)
```

with `<CLI>` written as the absolute path, e.g.
`Bash(/home/you/.local/bin/twg *)`.

## Errors

- On an auth error (expired or missing login), stop and tell the user to
  run `<CLI> login --force` in a separate terminal window (not with `!`: it
  needs an interactive terminal). Never run login or setup yourself.
- A transition to a status that does not exist: setup is incomplete; tell
  the user which status is missing.
- Any other error: read the CLI's help for that command once
  (`<CLI> jira workitem <command> --help`) and retry with the corrected
  shape; if it still fails, stop and report the exact error.
