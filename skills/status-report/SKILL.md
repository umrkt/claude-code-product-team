---
name: status-report
description: 'Use when the user asks the PO for a status report; gives the sources and the report format.'
user-invocable: false
---

# Status report ("give me a status report")

Read the board (tracker: list-open) and `git log --oneline -10 <default>`
(the default branch from `AGENTS.md`) fresh; never report from memory.
Reply in the user's language, short and in plain words (explain any term
the user may not know):

```
**Status — <date>**

Finished (since last report): <KEY> — <one line> (merge <sha7>)
In progress: <status>: <KEY> — <one line>, ...
Next (To Do): <first 3 KEYs — one line each>
Blockers: <KEY> — <what blocks it, what was tried>  | none
Decisions (since last report): <new lines in docs/product/DECISIONS.md> | none
Objected decisions: <decision — Reviewer's objection — tasks waiting> | none
Questions / suggestions: <collected items>          | none
```

Open questions: tracker: read each task that is not `Done` and list those
with a `Question for the user:` comment that has no answer after it (an
answer is a later `[User]` comment or a later comment with no role prefix).

Mention any tracker/git reconciliation you made, and any worker that ran
over 45 minutes. Do not change anything while reporting.
