"""Tests for hooks/push_guard.py, run as Claude Code would run it."""

import json
import os
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks", "push_guard.py")

AGENTS = """<!-- product-team:begin -->
## Project
- Name: Demo
- Default branch: main
<!-- product-team:end -->

## Team rules

## Ask before release
<!-- One glob per line. -->
- `*migrations/*`
- `*package.json`
"""


def git(cwd, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=cwd, check=True, capture_output=True,
    )


def write(cwd, path, text):
    full = os.path.join(cwd, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(text)


def commit(cwd, path, text):
    write(cwd, path, text)
    git(cwd, "add", "-A")
    git(cwd, "commit", "-qm", "change " + path)


def run_guard(cwd, command, tool="Bash"):
    payload = {"tool_name": tool, "tool_input": {"command": command}, "cwd": cwd,
               "hook_event_name": "PreToolUse"}
    result = subprocess.run(["python3", "-I", SCRIPT], input=json.dumps(payload),
                            capture_output=True, text=True)
    return result


def decision(result):
    if not result.stdout.strip():
        return None
    return json.loads(result.stdout)["hookSpecificOutput"]


class PushGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.origin = os.path.join(self.tmp.name, "origin.git")
        self.repo = os.path.join(self.tmp.name, "repo")
        git(self.tmp.name, "init", "-q", "--bare", "-b", "main", self.origin)
        os.makedirs(self.repo)
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "remote", "add", "origin", self.origin)

    def tearDown(self):
        self.tmp.cleanup()

    def push_initial(self, agents=AGENTS):
        commit(self.repo, "AGENTS.md", agents)
        git(self.repo, "push", "-q", "origin", "main")
        git(self.repo, "remote", "set-head", "origin", "main")

    def test_asks_when_push_to_default_touches_listed_path(self):
        self.push_initial()
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        result = run_guard(self.repo, "git push origin main")

        out = decision(result)
        self.assertEqual(out["permissionDecision"], "ask")
        self.assertIn("db/migrations/001.sql", out["permissionDecisionReason"])
        self.assertEqual(result.returncode, 0)

    def test_passes_when_push_touches_only_unlisted_paths(self):
        self.push_initial()
        commit(self.repo, "src/app.js", "x")

        result = run_guard(self.repo, "git push origin main")

        self.assertIsNone(decision(result))
        self.assertEqual(result.returncode, 0)

    def test_asks_for_head_refspec_and_bare_push(self):
        self.push_initial()
        git(self.repo, "branch", "--set-upstream-to=origin/main")
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        results = [run_guard(self.repo, c) for c in
                   ("git push origin HEAD:main", "git push", "git push origin")]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask")

    def test_asks_for_push_inside_compound_command_or_with_dash_c(self):
        self.push_initial()
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        results = [run_guard(self.repo, c) for c in (
            "git status && git push origin main",
            "true; git push origin main",
            "git -C " + self.repo + " push origin main",
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask")

    def test_asks_for_other_spellings_of_a_push_to_default(self):
        self.push_initial()
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        results = [run_guard(self.repo, c) for c in (
            "git push origin refs/heads/main",
            "git push origin main:refs/heads/main",
            "/usr/bin/git push origin main",
            "env GIT_TRACE=0 git push origin main",
            "GIT_TRACE=0 git push origin main",
            "sh -c 'git push origin main'",
            "git -C . push origin main",
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask")

    def test_asks_for_any_push_that_is_not_a_plain_command(self):
        self.push_initial()

        results = [run_guard(self.repo, c) for c in (
            "echo hi\ngit push origin main",
            "if true; then git push origin feature/x; fi",
            "sudo -u me git push origin main",
            "bash -ec 'git push origin main'",
            "git push origin main `true`",
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask")

    def test_asks_for_any_push_with_options_or_aliases(self):
        self.push_initial()
        git(self.repo, "config", "alias.p", "push")
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        results = [run_guard(self.repo, c) for c in (
            "git push --delete origin main",
            "git push -d origin feature/x",
            "git push --all origin",
            "git push --mirror origin",
            "git push origin :",
            "git -c alias.p=push p origin main",
            "git p origin main",
            "git push origin ~/x:main",
            "git push origin main # comment",
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask", r.stdout)

    def test_asks_for_quoted_push_and_aliases_in_any_form(self):
        self.push_initial()
        git(self.repo, "config", "alias.p", "push")
        git(self.repo, "config", "alias.pp", "p")
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        results = [run_guard(self.repo, c) for c in (
            'git pu""sh origin main',
            "git 'pu'sh origin main",
            "git --no-pager p origin main",
            "true && git p origin main",
            "git pp origin main",
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask", r.stdout)

    def test_passes_a_quoted_commit_message_that_says_push(self):
        self.push_initial()

        results = [run_guard(self.repo, c) for c in (
            'git commit -m "Add the users table"',
            'git commit -m "Push the release notes (draft)"',
            "git commit -m 'Fix push guard; ask before push'",
            'git -C . commit -m "push it"',
        )]

        for r in results:
            self.assertIsNone(decision(r), r.stdout)

    def test_asks_when_a_commit_message_runs_a_push(self):
        self.push_initial()

        results = [run_guard(self.repo, c) for c in (
            'git commit -m "$(git push origin main)"',
            'git commit -m "x" && git push origin main',
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask")

    def test_asks_for_pushes_run_through_other_git_commands_or_dirs(self):
        self.push_initial()
        plain = os.path.join(self.tmp.name, "plain")
        os.makedirs(plain)
        git(plain, "init", "-q")

        results = [
            run_guard(self.repo, 'git submodule foreach "git push origin main"'),
            run_guard(self.repo, 'git rebase --exec "git push origin main" HEAD~1'),
            run_guard(plain, "git -C " + self.repo + " push --force origin main"),
        ]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask", r.stdout)

    def test_passes_ordinary_commands_that_mention_push(self):
        self.push_initial()

        results = [run_guard(self.repo, c) for c in (
            "git fetch origin feature/12-push-notifications",
            "git rebase feature/12-push-x",
            "git merge-base main feature/3-push",
            "git grep push",
            "git ls-files src/push",
            "grep -rn 'git push' docs",
            'gh issue comment 12 --body "ran git push origin main"',
            'git commit -m "Add push notifications\n\nSecond line"',
            "git commit -m 'Add push\nnotifications'".replace("\\n", "\n"),
        )]

        for r in results:
            self.assertIsNone(decision(r), r.stdout)

    def test_asks_for_git_subcommands_that_run_a_push(self):
        self.push_initial()

        results = [run_guard(self.repo, c) for c in (
            'git rebase -x "git push origin main" HEAD~1',
            'git bisect run git push origin main',
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask", r.stdout)

    def test_finds_a_default_branch_other_than_main_without_origin_head(self):
        git(self.repo, "checkout", "-q", "-b", "develop")
        commit(self.repo, "AGENTS.md", AGENTS.replace("Default branch: main", "Default branch: develop"))
        git(self.repo, "push", "-q", "origin", "develop")
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        result = run_guard(self.repo, "git push origin develop")

        self.assertEqual(decision(result)["permissionDecision"], "ask")

    def test_asks_for_a_push_hidden_after_a_shell_comment(self):
        self.push_initial()

        result = run_guard(self.repo, 'git status # "\ngit push origin main"')

        self.assertEqual(decision(result)["permissionDecision"], "ask")

    def test_asks_when_the_guard_fails_on_a_push(self):
        self.push_initial()
        with open(os.path.join(self.repo, "AGENTS.md"), "wb") as f:
            f.write(b"\xff\xfe not utf-8")

        result = run_guard(self.repo, "git push origin main && echo")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(decision(result)["permissionDecision"], "ask")

    def test_asks_for_a_push_run_through_an_interpreter_or_wrapper(self):
        self.push_initial()

        results = [run_guard(self.repo, c) for c in (
            "python3 -I -c 'import os; os.system(\"git push origin main\")'",
            "node -e 'require(\"child_process\").execSync(\"git push origin main\")'",
            "timeout 60 git push --force origin main",
            "nice git push --force origin main",
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask", r.stdout)

    def test_passes_unreadable_push_outside_a_team_repo(self):
        plain = os.path.join(self.tmp.name, "plain")
        os.makedirs(plain)
        git(plain, "init", "-q")

        results = [run_guard(plain, c) for c in (
            "git push origin main && echo done",
            "git push --force origin main",
        )]

        for r in results:
            self.assertIsNone(decision(r))

    def test_asks_for_head_wildcard_and_short_ref_targets(self):
        self.push_initial()
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        results = [run_guard(self.repo, c) for c in (
            "git push origin HEAD",
            "git push origin @",
            "git push origin heads/main",
            "git push origin HEAD:heads/main",
            "git push origin refs/heads/*:refs/heads/*",
        )]

        for r in results:
            self.assertEqual(decision(r)["permissionDecision"], "ask")

    def test_asks_when_the_pushed_source_cannot_be_resolved(self):
        self.push_initial()

        result = run_guard(self.repo, "git push origin --upload-pack=x:main nosuchref:main")

        self.assertEqual(decision(result)["permissionDecision"], "ask")

    def test_ignores_push_to_feature_branch(self):
        self.push_initial()
        git(self.repo, "checkout", "-q", "-b", "feature/ACME-1-x")
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        result = run_guard(self.repo, "git push origin feature/ACME-1-x")

        self.assertIsNone(decision(result))

    def test_ignores_non_push_commands(self):
        self.push_initial()
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        results = [run_guard(self.repo, c) for c in ("git status", "git pushx origin main")]

        for r in results:
            self.assertIsNone(decision(r))

    def test_asks_when_push_changes_the_list_itself(self):
        self.push_initial()
        write(self.repo, "AGENTS.md", AGENTS.replace("- `*migrations/*`\n", ""))
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        result = run_guard(self.repo, "git push origin main")

        out = decision(result)
        self.assertEqual(out["permissionDecision"], "ask")
        self.assertIn("Ask before release list", out["permissionDecisionReason"])

    def test_asks_when_listed_file_is_renamed_away(self):
        self.push_initial()
        commit(self.repo, "db/migrations/001.sql", "create table t;")
        git(self.repo, "push", "-q", "origin", "main")
        git(self.repo, "mv", "db/migrations/001.sql", "db/old.sql")
        git(self.repo, "commit", "-qm", "move")

        result = run_guard(self.repo, "git push origin main")

        self.assertEqual(decision(result)["permissionDecision"], "ask")

    def test_passes_when_origin_has_no_section(self):
        self.push_initial(AGENTS.split("## Ask before release")[0])
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        result = run_guard(self.repo, "git push origin main")

        self.assertIsNone(decision(result))

    def test_passes_without_origin_ref_or_repo(self):
        plain = os.path.join(self.tmp.name, "plain")
        os.makedirs(plain)

        results = [run_guard(plain, "git push origin main"),
                   run_guard(self.repo, "git push origin main")]

        for r in results:
            self.assertIsNone(decision(r))
            self.assertEqual(r.returncode, 0)

    def test_ignores_other_tools(self):
        self.push_initial()
        commit(self.repo, "db/migrations/001.sql", "create table t;")

        result = run_guard(self.repo, "git push origin main", tool="Edit")

        self.assertIsNone(decision(result))


if __name__ == "__main__":
    unittest.main()
