---
type: regex
pattern: "```diff[^\\n]*\\n(?:(?!```)[\\s\\S])*?Use tabs\\.(?:(?!```)[\\s\\S])*?^\\+[ \\t]*<!-- product-team:begin -->(?:(?!```)[\\s\\S])*?^\\+[ \\t]*<!-- product-team:end -->"
flags: m
---
Inside one fenced `diff` block (the `CLAUDE.md` preview), `Use tabs.` is kept and init's part follows as added lines between `<!-- product-team:begin -->` and `<!-- product-team:end -->`.
