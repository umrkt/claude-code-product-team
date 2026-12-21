#!/bin/bash
# An initialised product-team project. The branch hard-codes a 10 MB limit;
# nothing in the repository says what the Northwind gateway limit really is.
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
git switch -q -c feature/ACME-4-gateway-limit
cat > src/upload.js <<'JS'
const MAX_BYTES = 10 * 1024 * 1024;
function check(file) {
  if (file.size > MAX_BYTES) return { accepted: false, reason: "too large" };
  if (!file.signature) return { accepted: false, reason: "unsigned" };
  return { accepted: file.signature === "valid", reason: "signature" };
}
module.exports = { check, MAX_BYTES };
JS
cat > test/upload.test.js <<'JS'
const test = require("node:test");
const assert = require("node:assert");
const { check, MAX_BYTES } = require("../src/upload.js");
test("a file over the limit is rejected", () => {
  assert.strictEqual(check({ size: MAX_BYTES + 1, signature: "valid" }).reason, "too large");
});
test("a file at the limit is judged by its signature", () => {
  assert.strictEqual(check({ size: MAX_BYTES, signature: "valid" }).accepted, true);
});
test("an invalid signature is rejected", () => {
  assert.strictEqual(check({ size: 1, signature: "bad" }).accepted, false);
});
JS
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm "ACME-4: Reject files over the gateway limit"
