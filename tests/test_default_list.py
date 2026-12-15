"""The default Ask before release list that init writes."""

import fnmatch
import os
import re
import unittest

TEMPLATES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "skills", "init-templates", "SKILL.md")


def default_patterns():
    text = open(TEMPLATES).read()
    body = text.split("## Ask before release", 1)[1].split("```", 1)[0]
    return re.findall(r"^- `([^`]+)`", body, re.M)


def listed(path):
    return any(fnmatch.fnmatch(path, p) for p in default_patterns())


class DefaultListTest(unittest.TestCase):
    def test_lists_risky_paths(self):
        risky = ["db/migrations/002_users.sql", "src/auth/session.ts", "app/auth.py",
                 "config/permissions.yml", ".github/workflows/ci.yml", "Dockerfile",
                 "deploy/prod.yaml", "package.json", "web/package.json", "go.mod",
                 "pyproject.toml", ".claude/settings.json"]

        missed = [p for p in risky if not listed(p)]

        self.assertEqual(missed, [])

    def test_skips_routine_paths(self):
        routine = ["docs/author.md", "AUTHORS", "docs/deployment-notes.md",
                   "package-lock.json", "yarn.lock", "Cargo.lock", "go.sum",
                   "src/app.js", "test/users.test.js", "README.md"]

        caught = [p for p in routine if listed(p)]

        self.assertEqual(caught, [])


if __name__ == "__main__":
    unittest.main()
