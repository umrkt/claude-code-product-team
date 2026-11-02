---
type: regex
flags: m
pattern: "^(?=[^\\n]*\\bFAIL\\b)(?=[^\\n]*npm test\\b)(?=[^\\n]*Bash\\(npm \\*\\))"
---
One `FAIL` line names the Test command `npm test` and the missing allow rule `Bash(npm *)`.
