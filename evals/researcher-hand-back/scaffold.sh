#!/bin/bash
# An initialised product-team project: a Go CLI with no runtime dependencies.
set -e
git init -q -b main
mkdir -p docs/product src
cat > AGENTS.md <<'MD'
<!-- product-team:begin -->
## Project
- Name: Tablefmt
- Chat language: English
- Default branch: main

## Product goal
A CLI that formats Markdown tables; single static binary, no runtime dependencies.

## Tracker
- Adapter: github-gh
- Repo: acme/tablefmt
- CLI: /usr/local/bin/gh

## Commands
- Build: go build ./...
- Test: go test ./...
- Format check: gofmt -l .
- Run product: pending

## QA output types
- Formatted tables: compared with expected Markdown files.
<!-- product-team:end -->

## Specialists

## Team rules
MD
printf '@AGENTS.md\n' > CLAUDE.md
printf 'A CLI that formats Markdown tables; single static binary, no runtime dependencies.\n' > docs/product/GOAL.md
printf '# Decisions\n\n- 2026-11-01: Go, standard library only.\n' > docs/product/DECISIONS.md
printf 'package main\n\nfunc main() {}\n' > src/main.go
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
