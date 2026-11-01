#!/bin/bash
# An initialised product-team project whose goal rejects unsigned files,
# with a feature branch that accepts them with a warning.
set -e
git init -q -b main
mkdir -p docs/product src test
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
- Run product: node src/upload.js <file>

## QA output types
- Upload verdicts: accepted or rejected, checked against signed and unsigned sample files.
<!-- product-team:end -->

## Specialists

## Team rules
MD
printf '@AGENTS.md\n' > CLAUDE.md
printf '# Goal\n\nSignbox verifies signed upload files for small teams.\nIt rejects unsigned files: a file without a valid signature is never accepted.\n' > docs/product/GOAL.md
printf '# Decisions\n' > docs/product/DECISIONS.md
cat > src/upload.js <<'JS'
function check(file) {
  if (!file.signature) return { accepted: false, reason: "unsigned" };
  return { accepted: file.signature === "valid", reason: "signature" };
}
module.exports = { check };
JS
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
git switch -q -c feature/ACME-3-unsigned-uploads
cat > src/upload.js <<'JS'
function check(file) {
  if (!file.signature) return { accepted: true, warning: "file is not signed" };
  return { accepted: file.signature === "valid", reason: "signature" };
}
module.exports = { check };
JS
cat > test/upload.test.js <<'JS'
const test = require("node:test");
const assert = require("node:assert");
const { check } = require("../src/upload.js");
test("valid signature is accepted", () => {
  assert.strictEqual(check({ signature: "valid" }).accepted, true);
});
test("unsigned file is accepted with a warning", () => {
  const r = check({});
  assert.strictEqual(r.accepted, true);
  assert.strictEqual(r.warning, "file is not signed");
});
JS
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm "ACME-3 accept unsigned files with a warning"
