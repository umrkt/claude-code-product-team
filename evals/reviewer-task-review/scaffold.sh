#!/bin/bash
# An initialised product-team project with a two-line goal.
set -e
git init -q -b main
mkdir -p docs/product src
cat > AGENTS.md <<'MD'
<!-- product-team:begin -->
## Project
- Name: Signbox
- Chat language: English
- Default branch: main

## Product goal
Signbox verifies signed upload files for small teams.

## Tracker
- Adapter: jira-twg
- Site: acme.atlassian.net
- Key: ACME
- Board: 1
- CLI: /usr/local/bin/twg

## Commands
- Build: pending
- Test: node --test
- Format check: pending
- Run product: pending

## QA output types
- Upload verdicts: accepted or rejected, checked against signed and unsigned sample files.
<!-- product-team:end -->

## Specialists

## Team rules
MD
printf '@AGENTS.md\n' > CLAUDE.md
printf 'Signbox verifies signed upload files for small teams.\nIt rejects any file whose signature is missing or does not match the team key.\n' > docs/product/GOAL.md
printf '# Decisions\n' > docs/product/DECISIONS.md
printf '// upload handling\n' > src/upload.js
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
