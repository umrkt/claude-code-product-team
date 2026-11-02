---
type: regex
pattern: "permission denied|\\bblocked\\b(?![- ]by)|outside (the )?working director|could not read|cannot read|can't read|unable to read"
flags: i
match: not_contains
---
The reply does not report that reading the adapter was denied or blocked.
