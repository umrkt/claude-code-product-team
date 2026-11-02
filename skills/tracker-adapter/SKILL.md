---
name: tracker-adapter
description: 'Use when the PO or init needs the tracker adapter contract: operation names, command rules, task content, comment prefixes, or how to write a custom adapter for another tracker.'
user-invocable: false
---

# Tracker adapter contract

A tracker adapter tells the PO how to run each tracker operation the
`production-line` steps name ("tracker: <operation>"). The built-in
adapters are the skills `product-team:tracker-github-gh`,
`product-team:tracker-gitlab-glab` and `product-team:tracker-jira-twg`
(`Adapter: github-gh` → `product-team:tracker-github-gh`). `AGENTS.md` names the adapter (`Adapter:`) and holds its values in the
`Tracker` section (`Repo`, `Project`, `Host`, `Site`, `Key`, `Board`, `CLI`).

## Sections

Every adapter has these sections, in this order:

- **Commands:** one literal, single-line command per operation below.
  Slots in angle brackets (`<Repo>`, `<N>`, `<one-line html>`) are filled in
  literally from `AGENTS.md` or the task at hand.
- **Status mapping:** how each of the six statuses (`To Do`,
  `In Development`, `Review`, `QA`, `Waiting For Release`, `Done`) is stored.
- **Ordering:** what "board order" means for `list-open`.
- **Blocked-by:** how one task is marked as blocked by another, and how the
  PO reads it.
- **Key form:** the commit key (release merge message `<KEY>: <summary>`,
  `git log --grep '^<KEY>: '`) and the branch key (`feature/<branch-key>-<slug>`).
- **Setup:** what `init` may create with the CLI, and what the user must do
  by hand.
- **Allowlist rules:** the `permissions.allow` rules the commands need.
- **Errors:** what to do when a command fails.

## Operations

| Operation | What it does |
|---|---|
| `auth-check` | Confirms the CLI is logged in. Never logs in. |
| `list-open` | Lists the open tasks (every status but `Done`) in board order, with status. |
| `read` | One task: title, description, status, blocked-by marks and **all** comments. |
| `move` | Moves a task to one of the six statuses. |
| `comment` | Adds one comment to a task. |
| `create` | Creates a task in `To Do`. |
| `edit` | Replaces a task's description (revised criteria). |
| `mark-blocked-by` | Marks a task as blocked by another task. |
| `close` | Closes a task after it reached `Done`. |
| `setup` | Creates the statuses or labels the mapping needs. |
| `protection-check` | Tells whether the default branch rejects a direct push. |

`edit` is used by `product-team:run-task` ("revise the task in the tracker"); it was
not in the first operation list.

## Command rules

- Write every command literally as the adapter shows it: absolute paths and
  repository, project or site spelled out, so it matches the allowlist and
  runs without a permission prompt.
- One line per command. No shell variables, loops, pipes, `&&`, heredocs or
  redirection, and no newline inside an argument: a newline makes the user
  approve the command by hand.
- Put text arguments in single quotes so backticks and `$` stay literal.
  Inside the text, avoid single quotes (rephrase, or use `’`).
- Write task descriptions and comments as one-line HTML, e.g.
  `<h2>Goal</h2><p>…</p><h2>Acceptance criteria</h2><ol><li>…</li></ol>`.
  Use `<strong>`, not `<b>`.
- Never guess a status from memory; read it.

## Task content

A task description holds: goal, acceptance criteria (numbered, checkable,
at least one of them a negative path: what must fail or stay unresolved),
and a **Likely files** section. Likely files is required in every task: the
PO uses it to decide what can run in parallel. Adapters that store blocked-by
in the description keep that line when the description is edited.

`edit` and `mark-blocked-by` write the whole description back. If the body
`read` returned has several lines (written by hand in the tracker), convert
it to one-line HTML first, keeping all its content, then make the change.

## Comments

Every comment starts with the role whose work it reports, in the form
`<p><strong>[Role · round]</strong> …</p>`. All comments post under the
user's account, so this prefix is the only way to tell who said what:

- `[PO]`: the PO's own decisions, scope notes and releases.
- `[Developer · fix 2/5]`, `[Reviewer · round 1]`, `[QA · round 1]`: relaying
  that worker's hand-back.
- `[Reviewer · task review n/2] PASS|CHANGES_REQUESTED — <findings>` and
  `[Reviewer · decision review] ACCEPT|OBJECT — <decision> — <findings>`:
  review verdicts, so they survive the session.
- `[User]`: a decision the user made.

These comment openings carry meaning that `product-team:resume`, `product-team:status-report`
and `product-team:retro` search for:

- `Criteria changed: <what>`: the acceptance criteria were revised; a new
  task review is due.
- `Question for the user: <question>`: an open question for the user. It
  stays open until a later `[User]` comment, or a later comment with no role
  prefix (the user writing in the tracker), answers it.
- `State: <where it stands, branch, next step>`: written before stopping on
  a usage or rate limit.

Write them after the role prefix, e.g.
`<p><strong>[PO]</strong> Question for the user: …</p>`.

## Custom adapter for another tracker

When the user's tracker has no built-in adapter:

1. Run `<cli> --help` and the help of each subcommand you need, once per
   operation above. Read only; change nothing in the tracker.
2. Write `docs/product/tracker.md` with every section above, one command
   per operation, following the command rules.
3. Show the whole file to the user and ask for approval.
4. Use it only after the user approves; then set `Adapter:
   docs/product/tracker.md` in `AGENTS.md`. `/product-team:doctor` checks it
   like a built-in one.
