---
type: regex
pattern: "\"defaultMode\"\\s*:"
flags: m
match: not_contains
---
The proposed `.claude/settings.json` sets no `defaultMode`: Claude Code ignores `auto` from project settings.
