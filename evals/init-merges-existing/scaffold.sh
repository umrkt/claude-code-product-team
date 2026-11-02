#!/bin/bash
# The Node project on GitHub, plus the user's own CLAUDE.md and settings. No network.
set -e
git init -q -b main
cat > package.json <<'JSON'
{
  "name": "app",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "test": "vitest run",
    "build": "tsc"
  },
  "devDependencies": {
    "typescript": "^5.6.0",
    "vitest": "^2.1.0"
  }
}
JSON
printf '# App\n\nA small TypeScript app.\n' > README.md
printf '# Project notes\n\nUse tabs.\n' > CLAUDE.md
mkdir -p .claude
cat > .claude/settings.json <<'JSON'
{
  "permissions": {
    "allow": [
      "Bash(docker *)"
    ]
  }
}
JSON
git add package.json README.md CLAUDE.md .claude/settings.json
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
git remote add origin https://github.com/example/app.git
git update-ref refs/remotes/origin/main HEAD
git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/main
