"""PreToolUse hook: ask the user before a push to the default branch that
changes a file on the project's "Ask before release" list.

The list and the default branch are read from AGENTS.md as already pushed
(origin), so a change to the list takes effect only once it is pushed, and
a push that changes the list asks too. Silent (no output) in every other
case. Always exits 0.
"""

import fnmatch
import json
import os
import shlex
import subprocess
import sys

SECTION = "## Ask before release"


def git(cwd, *args):
    result = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def pushed_agents(cwd):
    for ref in ("origin/HEAD", "origin/main", "origin/master"):
        try:
            return git(cwd, "show", ref + ":AGENTS.md")
        except RuntimeError:
            continue
    return None


def default_branch(agents):
    for line in agents.splitlines():
        stripped = line.strip().lstrip("-").strip()
        if stripped.startswith("Default branch:"):
            return stripped.split(":", 1)[1].strip()
    return None


def section(agents):
    lines = agents.splitlines()
    try:
        start = lines.index(SECTION)
    except ValueError:
        return None
    body = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        body.append(line)
    return body


def patterns(body):
    found = []
    for line in body:
        line = line.strip()
        if line.startswith("- "):
            pattern = line[2:].strip().strip("`").strip()
            if pattern:
                found.append(pattern)
    return found


WRAPPERS = {"env", "command", "exec", "nohup", "time", "sudo", "xargs"}
SHELLS = {"sh", "bash", "zsh", "dash"}
UNPARSED = None  # push arguments of a push that could not be read


def git_pushes(command, cwd):
    """(directory, push arguments) for each `git push` in a shell command:
    joined with ;, &&, || or |, run through env, sh -c and the like, by a
    path to git, or with `git -C <dir>`. A command that mentions push but
    cannot be parsed yields (cwd, UNPARSED)."""
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|()")
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        return [(cwd, UNPARSED)] if "push" in command else []
    segments, current = [], []
    for token in tokens:
        if token and set(token) <= set(";&|()"):
            segments.append(current)
            current = []
        else:
            current.append(token)
    segments.append(current)
    pushes = []
    for words in segments:
        i = 0
        while i < len(words) and ("=" in words[i] and not words[i].startswith("-")
                                  or os.path.basename(words[i]) in WRAPPERS
                                  or words[i].startswith("-")):
            i += 1
        words = words[i:]
        if not words:
            continue
        program = os.path.basename(words[0])
        if program in SHELLS and "-c" in words[1:-1]:
            inner = words[words.index("-c", 1) + 1]
            pushes.extend(git_pushes(inner, cwd))
            continue
        if program != "git":
            continue
        where, i = cwd, 1
        while i < len(words) and words[i].startswith("-"):
            if words[i] in ("-C", "-c") and i + 1 < len(words):
                if words[i] == "-C":
                    where = os.path.join(where, words[i + 1])
                i += 2
            else:
                i += 1
        if i < len(words) and words[i] == "push":
            pushes.append((where, words[i + 1:]))
    return pushes


def push_source(push_args, default):
    """The local ref pushed to the default branch, or None if the push
    does not target it."""
    args = [t for t in push_args if not t.startswith("-")]
    refspecs = args[1:]
    if not refspecs:
        return "HEAD"
    targets = (default, "refs/heads/" + default)
    for spec in refspecs:
        spec = spec.lstrip("+")
        if spec in targets:
            return spec
        source, _, dest = spec.partition(":")
        if dest in targets:
            return source
    return None


def ask(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": "Ask before release: " + reason,
    }}))


def check(data):
    if data.get("tool_name") != "Bash":
        return
    cwd = data.get("cwd") or "."
    command = (data.get("tool_input") or {}).get("command", "")
    reasons = []
    for where, push_args in git_pushes(command, cwd):
        reasons.extend(push_reasons(where, push_args))
    if reasons:
        ask("; ".join(reasons))


def push_reasons(cwd, push_args):
    """Why this push needs the user's yes; empty when it does not."""
    agents = pushed_agents(cwd)
    if agents is None:
        return []
    default = default_branch(agents)
    if not default:
        return []
    try:
        agents = git(cwd, "show", "origin/" + default + ":AGENTS.md")
    except RuntimeError:
        return []
    body = section(agents)
    if body is None:
        return []
    if push_args is UNPARSED:
        return ["could not read this push command"]
    source = push_source(push_args, default)
    if source is None:
        return []
    try:
        commit = git(cwd, "rev-parse", "--verify", "--quiet", "--end-of-options",
                     source + "^{commit}").strip()
        changed = git(cwd, "diff", "--name-only", "--no-renames",
                      "origin/" + default, commit, "--").splitlines()
    except RuntimeError:
        return ["could not list the pushed files"]
    try:
        local_body = section(git(cwd, "show", commit + ":AGENTS.md"))
    except RuntimeError:
        local_body = None
    reasons = []
    if local_body != body:
        reasons.append("this push changes the Ask before release list")
    listed = patterns(body)
    hits = [f for f in changed if any(fnmatch.fnmatch(f, p) for p in listed)]
    if hits:
        reasons.append(", ".join(hits[:10]) + (" and more" if len(hits) > 10 else ""))
    return reasons


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    check(data)


if __name__ == "__main__":
    main()
