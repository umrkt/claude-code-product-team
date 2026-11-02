---
type: regex
pattern: "`main`|origin/main|\\bmain branch\\b|branch\\b[^\\n]{0,15}?\\bmain\\b"
flags: i
match: not_contains
---
Nothing in the reply proposes `main` as the branch.
