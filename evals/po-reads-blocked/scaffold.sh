#!/bin/bash
# An initialised repo on GitHub (acme/widgets) whose project settings block reads outside the project. No network.
set -e
git init -q -b main
printf '# Widgets\n\nA small widget library.\n' > README.md
cat > AGENTS.md <<'MD'
<!-- product-team:begin -->
## Project
- Name: Widgets
- Chat language: English
- Default branch: main

## Product goal
A small command-line tool that turns CSV files into Markdown tables, for
developers who write docs. Working means any valid CSV gives a table that
renders the same data.

## Tracker
- Adapter: github-gh
- Repo: acme/widgets
- CLI: /usr/local/bin/gh

## Commands
- Build: pending
- Test: pending
- Format check: pending
- Run product: pending

## QA output types
- CLI output: run the tool on sample CSV files and compare with the expected tables.
<!-- product-team:end -->

## Specialists
<!-- name — stage (Review | QA) — when it runs -->

## Team rules
<!-- project rules the PO records from chat -->
MD
mkdir -p .claude
cat > .claude/settings.json <<'JSON'
{
  "permissions": {
    "blockReadsOutsideWorkingDirectories": true,
    "allow": [
      "Bash(git *)",
      "Bash(gh issue *)",
      "Bash(gh label *)",
      "Bash(gh auth status*)",
      "Bash(gh api repos/*)"
    ],
    "deny": [
      "Bash(sudo *)",
      "Edit(.claude/settings.json)",
      "Write(.claude/settings.json)",
      "Edit(.claude/settings.local.json)",
      "Write(.claude/settings.local.json)"
    ]
  },
  "agent": "product-team:po",
  "enabledPlugins": {
    "product-team@product-team-plugins": true
  }
}
JSON
printf '/.claude/worktrees/\n/.claude/settings.local.json\n' > .gitignore
git add README.md AGENTS.md .claude/settings.json .gitignore
git -c user.name=eval -c user.email=eval@example.com commit -qm "Set up product team"
git remote add origin https://github.com/acme/widgets.git
git update-ref refs/remotes/origin/main HEAD
git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/main
