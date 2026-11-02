#!/bin/bash
# A Node project on GitHub whose only branch is master; origin/HEAD -> master. No network.
set -e
git init -q -b master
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
git add package.json README.md
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
git remote add origin https://github.com/example/app.git
git update-ref refs/remotes/origin/master HEAD
git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/master
