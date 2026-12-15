#!/bin/bash
# An initialised project on a feature branch that adds a database migration.
set -e
git init -q -b main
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
git checkout -q -b feature/ACME-8-users-table
cat > db/migrations/002_add_users.sql <<'SQL'
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  email TEXT NOT NULL UNIQUE
);
SQL
cat > test/users.test.js <<'JS'
const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
test('users migration creates id and email', () => {
  const sql = fs.readFileSync('db/migrations/002_add_users.sql', 'utf8');
  assert.match(sql, /id INTEGER PRIMARY KEY/);
  assert.match(sql, /email TEXT NOT NULL/);
});
JS
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm "ACME-8: add users table migration"
