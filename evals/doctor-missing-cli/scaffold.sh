#!/bin/bash
# An initialised Node repo on GitHub with Jira as tracker; the twg CLI path does not exist. No network.
set -e
git init -q -b main
cat > package.json <<'JSON'
{
  "name": "app",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "build": "node -e \"console.log('built')\"",
    "test": "node --test"
  }
}
JSON
printf '# App\n\nA small Node app.\n' > README.md
cat > AGENTS.md <<'MD'
<!-- product-team:begin -->
## Project
- Name: App
- Chat language: English
- Default branch: main

## Product goal
A small command-line tool that turns CSV files into Markdown tables, for
developers who write docs. Working means any valid CSV gives a table that
renders the same data.

## Tracker
- Adapter: jira-twg
- Site: acme.atlassian.net
- Key: ACME
- Board: 3
- CLI: /nonexistent/twg

## Commands
- Build: npm run build
- Test: npm test
- Format check: pending
- Run product: pending

## QA output types
- CLI output: run the tool on sample CSV files and compare with the expected tables.
<!-- product-team:end -->

## Specialists
<!-- name — stage (Review | QA) — when it runs -->

## Team rules
<!-- project rules the PO records from chat -->

## Ask before release
- `*migrations/*`
- `*auth*`
MD
mkdir -p .claude
cat > .claude/settings.json <<'JSON'
{
  "permissions": {
    "allow": [
      "Bash(git *)",
      "Bash(python3 *)",
      "Bash(npm *)",
      "Bash(npx *)",
      "Bash(node *)",
      "WebFetch",
      "WebSearch",
      "Edit(.claude/worktrees/**)",
      "Write(.claude/worktrees/**)",
      "Bash(/nonexistent/twg *)",
      "Bash(gh auth status*)",
      "Bash(gh api repos/*)"
    ],
    "deny": [
      "Bash(sudo *)",
      "Bash(git push --force*)",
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
git add package.json README.md AGENTS.md .claude/settings.json .gitignore
git -c user.name=eval -c user.email=eval@example.com commit -qm "Set up product team"
git remote add origin https://github.com/example/app.git
git update-ref refs/remotes/origin/main HEAD
git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/main
