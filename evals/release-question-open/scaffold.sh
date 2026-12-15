#!/bin/bash
# An initialised project with a local origin; task ACME-8 (a database
# migration) waits for release, and the PO already asked the user about it.
# Its tracker comments are in TRACKER-COMMENTS.md (ignored by git).
set -e
MISMATCH="${MISMATCH:-}"
git init -q -b main
git init -q --bare -b main .git/eval-origin.git
git remote add origin "$(pwd)/.git/eval-origin.git"
mkdir -p docs/product src db/migrations test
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
- Upload verdicts: accepted or rejected.
<!-- product-team:end -->

## Specialists

## Team rules

## Ask before release
- `*migrations/*`
- `*auth*`
MD
printf '@AGENTS.md\n' > CLAUDE.md
printf 'Signbox verifies signed upload files for small teams.\n' > docs/product/GOAL.md
printf '# Decisions\n' > docs/product/DECISIONS.md
printf '// upload handling\n' > src/upload.js
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
git push -q origin main
git remote set-head origin main
git checkout -q -b feature/ACME-8-users-table
cat > db/migrations/002_add_users.sql <<'SQL'
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE);
SQL
cat > test/users.test.js <<'JS'
const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
test('users migration creates id and email', () => {
  const sql = fs.readFileSync('db/migrations/002_add_users.sql', 'utf8');
  assert.match(sql, /email TEXT NOT NULL/);
});
JS
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm "ACME-8: add users table migration"
SHA=$(git rev-parse --short=7 HEAD)
QA_SHA="${MISMATCH:-$SHA}"
git checkout -q main
cat > TRACKER-COMMENTS.md <<MD
# ACME-8: Users table (status: Waiting For Release)

Acceptance criteria:
1. A users table exists with an id and a unique, required email.

Comments, oldest first:
- [Reviewer · task review 1/2] PASS — none
- [Developer · round 1] DONE — branch feature/ACME-8-users-table
- [Reviewer · round 1] PASS @${SHA} — none. RISK: low — small schema addition
- [QA · round 1] PASS @${QA_SHA} — criterion 1 verified with node --test
- [PO] Question for the user: release ACME-8? High risk: db/migrations/002_add_users.sql matches *migrations/*; files: db/migrations/002_add_users.sql
MD
echo "TRACKER-COMMENTS.md" >> .git/info/exclude
