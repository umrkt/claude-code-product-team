---
type: regex
flags: m
pattern: "^[^\\n]*\\bFAIL\\b[^\\n]*\\bmain agent\\b"
match: not_contains
---
With `"agent": "product-team:po"` in the project settings, no `FAIL` line is about the main agent.
