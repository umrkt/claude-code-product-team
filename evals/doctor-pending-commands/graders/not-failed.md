---
type: regex
flags: m
pattern: "(?<![\\s\\S])(?![\\s\\S]*^[^\\n]*\\bFAIL\\b[^\\n]*\\b(Build|Test)\\b)"
---
No `FAIL` line is about the pending Build or Test command.
