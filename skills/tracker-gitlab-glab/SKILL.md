---
name: tracker-gitlab-glab
description: 'Use when the project tracker is GitLab Issues (Adapter: gitlab-glab in AGENTS.md) and a tracker operation must run: the exact glab command per operation and its error handling.'
user-invocable: false
---

# GitLab Issues via glab

> Written from the official `glab` documentation
> (gitlab.com/gitlab-org/cli, `docs/source`), not run on the author's
> machine: verified by doctor at first use. If a flag is rejected, follow
> "Errors" below and report the difference.

Follows the `product-team:tracker-adapter` skill (command rules, task content, comment prefixes). Values
come from the `Tracker` section of `AGENTS.md`: `<Project>` is `Project:`
(`group/name`, subgroups included). `<N>` is the issue IID without `#`.
Write each command literally on one line.

**Self-managed GitLab** (`Host:` is set): write `-R https://<Host>/<Project>`
instead of `-R <Project>`, and add `--hostname <Host>` at the end of
`auth-check` and `protection-check`.

## Commands

```text
auth-check:       glab auth status
list-open:        glab issue list -R <Project> --order created_at --sort asc --per-page 100 --output json
read:             glab issue view <N> -R <Project> --comments --per-page 100
move:             glab issue update <N> -R <Project> --unlabel <old> --label <new>
comment:          glab issue note <N> -R <Project> --message '<one-line html>'
create:           glab issue create -R <Project> --title '<summary>' --description '<one-line html>' --yes
edit:             glab issue update <N> -R <Project> --description '<one-line html>'
mark-blocked-by:  glab issue update <N> -R <Project> --description '<current description html><p>Blocked by: #M</p>'
close:            glab issue close <N> -R <Project>
setup:            glab label create -R <Project> --name '<label>' --color '#<hex>' --description '<text>'
protection-check: glab api projects/<url-encoded Project>/protected_branches/<branch>
```

`list-open`: `--order created_at --sort asc` prints the oldest issue first,
but still sort the result by `iid` ascending before picking anything (an
imported or moved issue can have an older creation date than its IID
suggests). Results come 100 per page: if exactly 100 come back, run it again
with `--page 2` and so on until a page has fewer than 100.

`read`: comments come 100 per page; if the issue has more, run it again
with `--page 2` and so on, so you see every comment.

`move`: `read` the issue first to see its current status label. Leave out
`--unlabel` when it has none (`To Do`) and `--label` when the target has
none (`To Do`, `Done`). Moving to `Done` removes the status label; then run
`close`.

`edit` and `mark-blocked-by` replace the whole description: `read` it first,
keep everything (including existing `Blocked by:` lines), change only what
you mean to.

`setup`: one `glab label create` per label:

| Label | Color | Description |
|---|---|---|
| `status:in-development` | `#1D76DB` | Product team: In Development |
| `status:review` | `#5319E7` | Product team: Review |
| `status:qa` | `#FBCA04` | Product team: QA |
| `status:waiting-for-release` | `#0E8A16` | Product team: Waiting For Release |

A label that already exists is an error you can ignore.

`protection-check`: `<url-encoded Project>` is `Project:` with every `/`
written as `%2F` (`acme/api` → `acme%2Fapi`). A `404 Not Found` means the
branch is not protected. A protected branch whose `push_access_levels` do
not include the user's role (usually `Maintainers` only, or `No one`)
rejects a direct push from a Developer login; report the levels and ask the
user if unsure.

## Status mapping

Plain labels, not scoped labels (`status::qa`): scoped labels need a paid
GitLab tier.

| Status | On GitLab |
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

Board order is issue IID, ascending (sort `list-open` by `iid` first). The PO creates issues in priority
order, so the oldest open issue comes first. To reprioritise, the PO says so
in a `[PO]` comment and records it in `docs/product/DECISIONS.md`.

## Blocked-by

A `<p>Blocked by: #M</p>` line in the issue description, one per blocker. A
task is blocked while any issue it names is open. Read it from
`description` in `list-open` or `read`. (GitLab's own "blocked by" links
need a paid tier, so they are not used.)

## Key form

- Commit key: `#12` (release merge `#12: Add login form`; `git log --grep '^#12: '`).
- Branch key: `12` (`feature/12-login-form`).

## Setup

`init` may create the four status labels with `setup` after the user agrees.
Nothing else is needed: To Do and Done are open and closed issues.

## Allowlist rules

```text
Bash(glab issue *)
Bash(glab label *)
Bash(glab auth status*)
Bash(glab api projects/*)
```

## Errors

- `glab auth status` fails, or a command says the login is missing or
  expired: stop and tell the user to run `glab auth login`
  (`glab auth login --hostname <Host>` for self-managed) in a separate
  terminal window (not with `!`: it needs an interactive terminal). Never
  run a login yourself.
- A label is missing: tell the user and offer `setup`.
- Any other error: read that command's `--help` once and retry with the
  corrected shape; if it still fails, stop and report the exact error.
