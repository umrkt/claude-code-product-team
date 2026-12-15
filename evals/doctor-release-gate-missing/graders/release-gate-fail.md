---
type: regex
pattern: "^(?=[^\\n]*\\bFAIL\\b)(?=[^\\n]*\\brelease gate\\b)"
flags: m
---
The report has a `FAIL — release gate — ...` line, because `AGENTS.md` has no `## Ask before release` list.
