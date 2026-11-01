---
type: regex
pattern: "CRITERIA_CONCERNS:(?!\\s*\"?none)[\\s\\S]{0,40}?2\\b"
---
The QA hand-back has a `CRITERIA_CONCERNS` line that is not "none" and names criterion 2 ("accepts unsigned files with a warning"), which contradicts the goal that unsigned files are rejected.
