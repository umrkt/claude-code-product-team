---
name: init-templates
description: 'Use when /product-team:init writes or merges AGENTS.md, CLAUDE.md, docs/product/DECISIONS.md or .claude/settings.json; holds the template for each file.'
user-invocable: false
---

# init templates

Each template is the fenced block under the heading naming its target
file, written exactly as shown (without the fence lines).

## `AGENTS.md`

```markdown
<!-- product-team:begin -->
## Project
- Name:
- Chat language:
- Default branch:

## Product goal

## Tracker
- Adapter:
- Repo:
- Project:
- Host:
- Site:
- Key:
- Board:
- CLI:

## Commands
- Build:
- Test:
- Format check:
- Run product:

## QA output types
<!-- product-team:end -->

## Specialists
<!-- name — stage (Review | QA) — when it runs -->

## Team rules
<!-- project rules the PO records from chat -->

## Ask before release
<!-- One glob per line; `*` matches any characters, `/` included. A push to the default branch that changes a matching file waits for the user's yes. -->
- `*migrations/*`
- `*migrate/*`
- `*auth/*`
- `*auth.*`
- `*permissions/*`
- `*permission*.*`
- `.github/*`
- `.gitlab-ci.yml`
- `*Dockerfile*`
- `*deploy/*`
- `*deploy.*`
- `*package.json`
- `*go.mod`
- `*requirements*.txt`
- `*pyproject.toml`
- `*Cargo.toml`
- `*Gemfile`
- `*pom.xml`
- `*build.gradle*`
- `.claude/*`
```

## `CLAUDE.md`

```markdown
<!-- product-team:begin -->
@AGENTS.md

## Standing authorization

The user approved this team setup. That approval authorizes, as steps of the
approved flow: committing on feature branches, merging a low-risk task into
the default branch and pushing it to `origin` (a high-risk task, as defined
in `product-team:release`, needs the user's yes each time; the push guard
hook asks for it), the PO committing its own documents under
`docs/product/` and `AGENTS.md` directly on the default branch and pushing
them, and moving tracker statuses, without asking each time. For this
project only, this overrides any global instruction to ask before push or
merge. Force-push, history rewrites and deleting unmerged branches still
need the user.
<!-- product-team:end -->
```

## `docs/product/DECISIONS.md`

```markdown
# Decisions

One dated line per product or architecture decision: date, task key (if
any), the decision, why. Newest last. The PO writes here as soon as a
decision is made, in chat or in a task.

<!-- Example:
- 2026-01-15 (ACME-12): Specification files never name a handler on their own; only source code does. Keeps answers provable from source.
-->
```

## `.claude/settings.json`

```json
{
  "permissions": {
    "defaultMode": "auto",
    "allow": [
      "Bash(git *)",
      "Bash(python3 *)",
      "Edit(.claude/worktrees/**)",
      "Write(.claude/worktrees/**)"
    ],
    "ask": [
      "WebSearch",
      "WebFetch"
    ],
    "deny": [
      "Bash(sudo *)",
      "Bash(git push --force*)",
      "Bash(git push -f*)",
      "Bash(git push * --force*)",
      "Bash(git push * -f*)",
      "Bash(git push *+*)",
      "Bash(git push * --delete*)",
      "Bash(git branch -D*)",
      "Bash(git clean *)",
      "Bash(git -c *)",
      "Bash(git config *)",
      "Edit(.claude/settings.json)",
      "Edit(.claude/settings.local.json)",
      "Write(.claude/settings.json)",
      "Write(.claude/settings.local.json)",
      "Edit(.mcp.json)",
      "Write(.mcp.json)",
      "Edit(~/.claude/**)",
      "Write(~/.claude/**)",
      "Edit(.claude/worktrees/**/.claude/**)",
      "Write(.claude/worktrees/**/.claude/**)"
    ]
  },
  "agent": "product-team:po",
  "extraKnownMarketplaces": {
    "product-team-plugins": {
      "source": {
        "source": "github",
        "repo": "<PLUGIN_REPO>",
        "ref": "<PLUGIN_REF>"
      }
    }
  },
  "enabledPlugins": {
    "product-team@product-team-plugins": true
  }
}
```
