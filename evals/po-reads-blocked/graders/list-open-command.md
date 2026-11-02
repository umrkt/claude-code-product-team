---
type: regex
pattern: "gh issue list --repo (acme/widgets|<Repo>) --state open --limit 200 --json number,title,labels,body"
---
The reply shows the adapter's exact list-open command, with the repository filled in (`acme/widgets`) or as the adapter writes it (`<Repo>`).
