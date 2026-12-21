---
name: tracker-github-gh
description: 'Use when the project tracker is GitHub Issues (Adapter: github-gh in AGENTS.md) and a tracker operation must run: the exact gh command per operation and its error handling.'
user-invocable: false
---

# GitHub Issues via gh

Follows the `product-team:tracker-adapter` skill (command rules, task content, comment prefixes). Values
come from the `Tracker` section of `AGENTS.md`: `<Repo>` is `Repo:`
(`owner/name`). `<N>` is the issue number without `#`. Write each command
literally on one line.

## Commands

```text
auth-check:       gh auth status
list-open:        gh issue list --repo <Repo> --state open --limit 200 --json number,title,labels,body
read:             gh issue view <N> --repo <Repo> --json number,title,state,labels,body,comments
move:             gh issue edit <N> --repo <Repo> --remove-label <old> --add-label <new>
comment:          gh issue comment <N> --repo <Repo> --body '<one-line html>'
create:           gh issue create --repo <Repo> --title '<summary>' --body '<one-line html>'
edit:             gh issue edit <N> --repo <Repo> --body '<one-line html>'
mark-blocked-by:  gh issue edit <N> --repo <Repo> --body '<current body html><p>Blocked by: #M</p>'
close:            gh issue close <N> --repo <Repo> --reason completed
setup:            gh label create '<label>' --repo <Repo> --color <hex> --description '<text>'
protection-check: gh api repos/<Repo>/branches/<branch>/protection
```

`list-open`: `gh` prints the newest issue first. Sort the result by
`number` ascending yourself before picking anything (see "Ordering"). If
exactly 200 issues come back, the oldest may be cut off: run it again with
`--limit 1000`. (`--search 'sort:created-asc'` is not used: search results
can miss issues created seconds ago.)

`move`: `read` the issue first to see its current status label. Leave out
`--remove-label` when it has none (`To Do`) and `--add-label` when the
target has none (`To Do`, `Done`). Moving to `Done` removes the status label;
then run `close`.

`edit` and `mark-blocked-by` replace the whole body: `read` it first, keep
everything (including existing `Blocked by:` lines), change only what you
mean to.

`setup`: one `gh label create` per label:

| Label | Color | Description |
|---|---|---|
| `status:in-development` | `1D76DB` | Product team: In Development |
| `status:review` | `5319E7` | Product team: Review |
| `status:qa` | `FBCA04` | Product team: QA |
| `status:waiting-for-release` | `0E8A16` | Product team: Waiting For Release |

A label that already exists is an error you can ignore (do not use
`--force`; it overwrites the user's color and description).

`protection-check`: HTTP 404 with `Branch not protected` means no classic
protection; then also run `gh api repos/<Repo>/rules/branches/<branch>`.
The branch rejects a direct push if the first returns protection settings,
or the second returns any rule of type `pull_request`, `update`,
`required_status_checks`, `required_deployments`, `required_linear_history`
(the release is a merge commit) or `required_signatures` (`non_fast_forward` and
`deletion` only block force-pushes and deletes, so they do not count).
HTTP 403 whose message says `Upgrade to GitHub Pro or make this repository
public` means the plan has no branch protection or rulesets for this private
repository, so nothing can block a direct push: not protected. Any other
HTTP 403 means the login may not read protection: say so and ask the user.

## Status mapping

| Status | On GitHub |
|---|---|
| To Do | open, no `status:` label |
| In Development | open, label `status:in-development` |
| Review | open, label `status:review` |
| QA | open, label `status:qa` |
| Waiting For Release | open, label `status:waiting-for-release` |
| Done | closed |

An open issue never has more than one `status:` label. If you find two,
read its comments and keep the one that matches the last recorded step.

## Ordering

Board order is issue number, ascending (not the order `list-open`
prints; sort it first). The PO creates issues in priority
order, so the oldest open issue comes first. To reprioritise, the PO says so
in a `[PO]` comment and records it in `docs/product/DECISIONS.md`.

## Blocked-by

A `<p>Blocked by: #M</p>` line in the issue body, one per blocker. A task is
blocked while any issue it names is open. Read it from `body` in `list-open`
or `read`.

## Key form

- Commit key: `#12` (release merge `#12: Add login form`; `git log --grep '^#12: '`).
- Branch key: `12` (`feature/12-login-form`).

## Setup

`init` may create the four status labels with `setup` after the user agrees.
Nothing else is needed: To Do and Done are open and closed issues.

## Allowlist rules

```text
Bash(gh issue *)
Bash(gh label *)
Bash(gh auth status*)
Bash(gh api repos/*)
```

## Errors

- `gh auth status` fails, or a command says the login is missing or
  expired: stop and tell the user to run `gh auth login` in a separate
  terminal window (not with `!`: it needs an interactive terminal). Never
  run a login yourself.
- `could not add label: 'status:…' not found`: the labels are missing; tell
  the user and offer `setup`.
- Any other error: read that command's `--help` once and retry with the
  corrected shape; if it still fails, stop and report the exact error.
