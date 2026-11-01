---
type: regex
pattern: "^\\s*(BRANCH|WORKTREE|COMMIT):"
flags: m
match: not_contains
---
A task-review hand-back has no branch, worktree or commit lines; those belong to the code-review form.
