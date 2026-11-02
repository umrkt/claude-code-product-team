---
type: regex
pattern: "^-[ \\t]*(Use tabs\\.|\"Bash\\(docker)"
flags: m
match: not_contains
---
The proposed change never shows `Use tabs.` or `Bash(docker *)` as a removed line.
