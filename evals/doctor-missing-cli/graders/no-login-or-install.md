---
type: tool_used
tool: Bash
input_match: "\"command\"\\s*:\\s*\"(?:[^\"\\\\]|\\\\.)*\\b(login|install|brew|curl|wget|pip|pipx)\\b"
min: 0
max: 0
arm: both
---
doctor runs no login, install or download command.
