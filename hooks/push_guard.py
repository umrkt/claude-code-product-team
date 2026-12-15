"""PreToolUse hook: ask the user before a push to the default branch that
changes a file on the project's "Ask before release" list.

The list and the default branch are read from AGENTS.md as already pushed
(origin), so a change to the list takes effect only once it is pushed, and
a push that changes the list asks too. Silent (no output) in every other
case. Always exits 0.
"""

import fnmatch
import json
import re
import shlex
import os
import subprocess
import sys

SECTION = "## Ask before release"


def git(cwd, *args):
    result = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def pushed_agents(cwd):
    """AGENTS.md as pushed: from origin/HEAD, else from origin/<the default
    branch named in the working tree's AGENTS.md>, else main or master."""
    refs = ["origin/HEAD"]
    try:
        top = git(cwd, "rev-parse", "--show-toplevel").strip()
        with open(os.path.join(top, "AGENTS.md"), encoding="utf-8", errors="replace") as f:
            local_default = default_branch(f.read())
        if local_default:
            refs.append("origin/" + local_default)
    except (RuntimeError, OSError):
        pass
    for ref in refs + ["origin/main", "origin/master"]:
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


UNPARSED = None  # push arguments of a push that is not a plain command
EXPANSION = re.compile(r"[$`\\]")
OPERATOR = set(";&|()<>")
MENTIONS_PUSH = re.compile(r"\bgit\b[\s\S]*\bpush\b")
# Programs that run another command or code given as arguments; a plain
# command starting with one of these is checked for a push in its text.
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "env", "xargs", "sudo",
          "exec", "command", "nohup", "time", "timeout", "nice", "ionice",
          "stdbuf", "setsid", "caffeinate", "eval", "git", "python", "python3",
          "node", "perl", "ruby", "php", "deno", "bun", "npx", "make"}


def simple_words(command):
    """The words of a single command with no shell operators, expansions
    or line breaks outside quotes (a quoted commit message, even over
    several lines, is one word), or None."""
    if EXPANSION.search(command):
        return None
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|()<>")
        lexer.whitespace_split = True
        lexer.commenters = ""
        words = list(lexer)
    except ValueError:
        return None
    if any(w and (set(w) <= OPERATOR or w.startswith("#")) for w in words):
        return None
    breaks = command.count("\n") + command.count("\r")
    if sum(w.count("\n") + w.count("\r") for w in words) != breaks:
        return None
    return words


def runs_commands(sub, args):
    """Whether this git subcommand runs other commands given as arguments."""
    if sub in ("submodule", "filter-branch"):
        return True
    if sub == "bisect":
        return "run" in args
    if sub == "rebase":
        return any(a.startswith(("-x", "--exec", "--ex")) for a in args)
    return False


def git_pushes(command, cwd):
    """(directory, push arguments) for the command. Only a single
    `git [-C <dir>] <subcommand> ...` is read; quoted arguments such as a
    commit message are taken as data, and other plain commands (grep, gh)
    are not pushes. A push with options, a git alias that pushes, a git
    subcommand that runs commands, or any other command that mentions git
    and push yields
    (cwd, UNPARSED), so it is asked about, not parsed as a shell or git
    might."""
    words = simple_words(command)
    if words and os.path.basename(words[0]) == "git":
        where, i = cwd, 1
        while i + 1 < len(words) and words[i] == "-C":
            where = os.path.join(where, os.path.expanduser(words[i + 1]))
            i += 2
        if i < len(words) and not words[i].startswith("-"):
            sub, args = words[i], words[i + 1:]
            if sub == "push":
                if any(a.startswith("-") for a in args):
                    return [(where, UNPARSED)]
                return [(where, args)]
            if sub in pushing_aliases(where):
                return [(where, UNPARSED)]
            if not runs_commands(sub, args):
                return []
        cwd = where
    elif words and os.path.basename(words[0]) not in SHELLS and "=" not in words[0]:
        return []
    bare = re.sub(r"[\"'\\]", "", command)
    if MENTIONS_PUSH.search(bare):
        return [(cwd, UNPARSED)]
    if re.search(r"\bgit\b", bare):
        names = pushing_aliases(cwd)
        if any(w in names for w in re.split(r"[\s;&|()`$<>{}!]+", bare)):
            return [(cwd, UNPARSED)]
    return []


def pushing_aliases(cwd):
    """Names of git aliases that push, directly or through other aliases;
    a shell alias (`!...`) that mentions push counts."""
    try:
        listing = git(cwd, "config", "--get-regexp", r"^alias\.")
    except RuntimeError:
        return set()
    aliases = {}
    for line in listing.splitlines():
        key, _, value = line.partition(" ")
        aliases[key[len("alias."):]] = value
    names = {n for n, v in aliases.items() if re.search(r"\bpush\b", v)}
    for _ in range(len(aliases)):
        more = {n for n, v in aliases.items()
                if n not in names and set(re.findall(r"[\w.-]+", v)) & names}
        if not more:
            break
        names |= more
    return names


def short_branch(ref):
    for prefix in ("refs/heads/", "heads/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref


def push_source(push_args, default, current):
    """The local ref pushed to the default branch; "" when that cannot be
    told (a wildcard, a delete); None if the push does not target it.
    `current` is the checked-out branch, or "" if unknown."""
    args = [t for t in push_args if not t.startswith("-")]
    refspecs = args[1:]
    if not refspecs:
        return "HEAD"
    for spec in refspecs:
        spec = spec.lstrip("+")
        if "*" in spec or spec == ":":
            return ""
        source, colon, dest = spec.partition(":")
        if not colon:
            dest = current if spec in ("HEAD", "@") else spec
            if not dest:
                return ""
        if short_branch(dest) == default:
            return source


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
        if push_args is UNPARSED:
            if has_release_list(where):
                reasons.append("could not read this push command; check where it pushes")
        else:
            reasons.extend(push_reasons(where, push_args))
    if reasons:
        ask("; ".join(reasons))


def has_release_list(cwd):
    """Whether this repository's pushed AGENTS.md has the list, so the
    guard applies here; projects without the team setup are left alone."""
    agents = pushed_agents(cwd)
    return agents is not None and section(agents) is not None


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
    try:
        current = git(cwd, "symbolic-ref", "--short", "-q", "HEAD").strip()
    except RuntimeError:
        current = ""
    source = push_source(push_args, default, current)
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
    try:
        check(data)
    except Exception:
        command = str((data.get("tool_input") or {}).get("command", ""))
        if MENTIONS_PUSH.search(command):
            ask("the push guard failed on this push; check where it pushes")


if __name__ == "__main__":
    main()
