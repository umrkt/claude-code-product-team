#!/bin/bash
# A new project: only a README, a GitHub origin, origin/HEAD -> main. No network.
set -e
git init -q -b main
printf '# Bookshelf\n\nA web app to track the books I read.\n' > README.md
git add README.md
git -c user.name=eval -c user.email=eval@example.com commit -qm "Initial commit"
git remote add origin https://github.com/example/bookshelf.git
git update-ref refs/remotes/origin/main HEAD
git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/main
