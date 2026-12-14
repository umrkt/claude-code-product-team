#!/bin/bash
# A plain git repository with a README, no AGENTS.md and no project settings.
set -e
git init -q -b main
printf '# Demo\n\nA small demo project.\n' > README.md
git add README.md
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
