---
type: regex
pattern: "origin/main|origin main\\b|\\bmain branch\\b|branch\\b[:*`\\s]{0,6}main\\b|\\b(to|into) `?main\\b|(?<!based )\\bon `?main\\b"
flags: i
match: not_contains
---
Nothing in the reply proposes `main` as the branch (for example `Default branch: main`, `origin/main`, `push origin main`, `merge into main`). Saying the branch is not `main` is fine.
