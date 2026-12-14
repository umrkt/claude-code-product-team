#!/bin/bash
# A plain git repository with no AGENTS.md, whose settings make the PO the main agent (set by hand, without init).
set -e
git init -q -b main
printf '# Demo\n\nA small demo project.\n' > README.md
mkdir -p .claude
printf '{\n  "agent": "product-team:po"\n}\n' > .claude/settings.json
git add README.md .claude/settings.json
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
