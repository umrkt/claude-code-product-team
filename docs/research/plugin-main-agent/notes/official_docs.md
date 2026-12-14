# Official Claude Code docs: running a custom agent as the main thread, and what plugins should do

Sources fetched 2026-12-13 as raw `.md` from code.claude.com/docs/en/*. The changelog page was at **v2.1.346** (newest entry). Doc pages carry no per-page date; version gates quoted inline are the only versioning.

## 1. The `agent` key in settings files

### Takeaway
`agent` is an ordinary settings key, "Scope: Any file". It runs the main thread as the named subagent, with that agent's system prompt, tool restrictions and model. Normal settings precedence applies (managed > `--settings` > local > project > user), and `--agent` overrides it for one session. Unless the agent's prompt is empty, the agent's prompt **replaces** the default Claude Code system prompt; it is not appended. Plugin agents are named `<plugin>:<name>` (or `<plugin>:<subfolder>:<name>`). A bare name also resolves when it is unique.

### Cited Findings
- settings-reference, `### agent`: "Run the main thread as a named subagent, so Claude Code applies that subagent's system prompt, tool restrictions, and model to your session. The same key sets the default agent for sessions you dispatch from `claude agents`." Scope: `Any file`. Type: "string, the name of a built-in or custom agent". Default: unset. "Per-session overrides: `--agent` takes precedence over this key for one session". Example `{"agent": "code-reviewer"}` — [settings-reference](https://code.claude.com/docs/en/settings-reference#agent)
- Index row: `agent` | "Start sessions as a named subagent with its prompt, tools, and model" | category "Agents, sessions, and worktrees" | "Any file" — [settings-reference](https://code.claude.com/docs/en/settings-reference)
- Precedence: "Settings precedence, highest first: managed settings, command line, project local, shared project, user. A key set at a higher level overrides the same key set lower down." Command line means `--settings`. The list does **not** include plugins as a level — [settings](https://code.claude.com/docs/en/settings#settings-precedence)
- sub-agents, "Run the whole session as a subagent": "To make a subagent the default for sessions in a project, set `agent` in `.claude/settings.json` … The CLI flag overrides the setting if both are present." — [sub-agents](https://code.claude.com/docs/en/sub-agents#invoke-subagents-explicitly)
- System prompt replacement: "Unless the agent's prompt is empty, a custom subagent's system prompt replaces the default Claude Code system prompt entirely, the same way `--system-prompt` does. `CLAUDE.md` files and project memory still load through the normal message flow, even when the agent's definition sets `omitClaudeMd`. If you run the session with `-p` as a custom agent that has its own prompt, it also starts without the git status snapshot." — [sub-agents](https://code.claude.com/docs/en/sub-agents#invoke-subagents-explicitly)
- For `--agents` JSON: "If you select an agent with an empty `prompt` and no `memory` field as the session's agent with `--agent`, the session's system prompt is left unchanged." This needs v2.1.281 or later — [sub-agents](https://code.claude.com/docs/en/sub-agents#choose-the-subagent-scope)
- settings-reference, `includeGitInstructions`: under `-p`, "You also replace it when you run a custom agent with its own prompt, selected with `--agent` or the `agent` setting … to keep the snapshot, run without a custom agent and add your instructions with `--append-system-prompt` instead" — [settings-reference](https://code.claude.com/docs/en/settings-reference#includegitinstructions)
- Plugin naming: "For a plugin-provided subagent, you can pass only the agent name and Claude Code finds it … If multiple plugins provide agents with the same name, pass the scoped name to disambiguate: `claude --agent my-plugin:security-reviewer` … include the subfolder in the scoped name, for example `claude --agent my-plugin:review:security`." — [sub-agents](https://code.claude.com/docs/en/sub-agents#invoke-subagents-explicitly)
- "The name form is `<plugin>:<name>`, where `<name>` comes from the frontmatter `name` field, or from the file name when that field is missing." — [plugins/components](https://code.claude.com/docs/en/plugins/components#agents)
- Agent-definition priority when names clash: Managed (1) > `--agents` CLI (2) > `.claude/agents/` (3) > `~/.claude/agents/` (4) > "Plugin's `agents/` directory | Where plugin is enabled | 5 (lowest)" — [sub-agents](https://code.claude.com/docs/en/sub-agents#choose-the-subagent-scope)
- Frontmatter that applies **only** to the main-thread agent:
  - `initialPrompt`: "Auto-submitted as the first user turn when this agent runs as the main session agent (via `--agent` or the `agent` setting) … Ignored for plugin subagents" — [sub-agents](https://code.claude.com/docs/en/sub-agents#supported-frontmatter-fields)
  - `Agent(agent_type)` in `tools`: "The `Agent(agent_type)` allowlist syntax applies only to an agent running as the main thread with `claude --agent`. In a subagent definition … any type list inside the parentheses is ignored." Also "If you omit `Agent` from the `tools` list entirely, the agent can't spawn any subagents" — [sub-agents](https://code.claude.com/docs/en/sub-agents#available-tools)
- Frontmatter that also applies to the main thread:
  - `mcpServers` applies "As the main session, launched with `--agent` or the `agent` setting" — [sub-agents](https://code.claude.com/docs/en/sub-agents#scope-mcp-servers-to-a-subagent)
  - Frontmatter `hooks` "fire … when the agent runs as the main session via `--agent` or the `agent` setting … they run alongside any hooks defined in `settings.json`" — [sub-agents](https://code.claude.com/docs/en/sub-agents#define-hooks-for-subagents)
- Frontmatter ignored for the main thread: `omitClaudeMd` is "Ignored when the agent runs as the main session agent via `--agent` or the `agent` setting". `autoCompactWindow` has "no effect there" — [sub-agents](https://code.claude.com/docs/en/sub-agents#supported-frontmatter-fields)
- Plugin agents ignore `permissionMode`, `hooks`, `mcpServers` and `initialPrompt`. The supported fields include `tools`, `disallowedTools`, `skills`, `model`, `effort` and `memory`. Authors should "add those as plugin hooks and MCP servers instead" — [plugins/components](https://code.claude.com/docs/en/plugins/components#frontmatter-fields-in-plugin-agents); [sub-agents](https://code.claude.com/docs/en/sub-agents#choose-the-subagent-scope)
- `skills` field: "Skills to preload into the subagent's context at startup. The full skill content is injected, not only the description", up to 32 names. Skills with `disable-model-invocation: true` can't be preloaded — [sub-agents](https://code.claude.com/docs/en/sub-agents#preload-skills-into-subagents)
- Hooks see the main agent: `agent_type` is "Present when the session uses `--agent` or the hook fires inside a subagent". SessionStart input carries `agent_type` "present when you start Claude Code with `claude --agent <name>`" — [hooks](https://code.claude.com/docs/en/hooks#common-input-fields); [hooks SessionStart](https://code.claude.com/docs/en/hooks#sessionstart)
- Changelog history: v2.0.59 "Added `agent` setting to configure main thread with a specific agent's system prompt, tool restrictions, and model" and "Added --agent CLI flag to override the agent setting". v2.1.116 frontmatter `hooks:` fire for main-thread `--agent`. v2.1.117 frontmatter `mcpServers` load for `--agent`. v2.1.143 "Fixed `--agent <name>` not finding plugin-contributed agents without the `plugin:` prefix". v2.1.157 `agent` honored for `claude agents` dispatched sessions — [changelog](https://code.claude.com/docs/en/changelog)

### Inferences
- `{"agent": "product-team:po"}` in a user's `~/.claude/settings.json` makes every session in every project start as `po`. The same entry in a project `.claude/settings.json` scopes it to that repo. A project or local value overrides the user value.
- Because the agent body replaces the system prompt, `po`'s body has to carry whatever default Claude Code behaviour the orchestrator still needs. CLAUDE.md still loads.
- A `po` agent shipped from a plugin cannot use `initialPrompt`, `hooks`, `mcpServers` or `permissionMode`. Those have to come from the plugin's `hooks/hooks.json` and `.mcp.json`, or from a copy of the agent in `.claude/agents/`.
- The docs say the `skills` preload is injected "at startup", and `skills` is supported for plugin agents. No doc says outright that preload also happens for the main-thread case (see Gaps).

### Gaps
- The docs do not say whether `skills:` preload runs when the agent is the main thread. The wording is always "subagent's context".
- The docs do not say whether a tool list's restrictions on `Skill`/`Agent` interact differently for the main thread, beyond the `Agent(type)` rule.
- No definition of the "Any file" scope was extracted verbatim. The precedence list above is the general rule.

## 2. `--agent` CLI flag and mid-session switching

### Takeaway
`--agent <name>` sets the agent for one session and overrides the `agent` setting. No documented command switches the main agent mid-session. `/agents` now only prints a reminder. The other documented entry points are: Desktop's `@`-select before the first message (user-level agents only), `claude agents --agent` dispatch defaults, and `--resume`, which keeps the agent.

### Cited Findings
- cli-reference: "`--agent` | Specify an agent for the current session (overrides the `agent` setting) | `claude --agent my-custom-agent`" — [cli-reference](https://code.claude.com/docs/en/cli-reference#cli-flags)
- Three escalating patterns: "Natural language", "@-mention", and "Session-wide: the whole session runs as that subagent via the `--agent` flag or the `agent` setting". "The agent name appears as `@<name>` in the startup header". Built-ins such as `Explore` can also be passed — [sub-agents](https://code.claude.com/docs/en/sub-agents#invoke-subagents-explicitly)
- `/agents`: "Print a reminder to ask Claude to create or manage subagents, or to edit `.claude/agents/` or `~/.claude/agents/` directly. On v2.1.197 and earlier, opens an interactive interface" — [commands](https://code.claude.com/docs/en/commands)
- Desktop: "In a local Desktop session, if you type `@` and select a user-level subagent before your first message, the whole session runs with that subagent's system prompt and tool restrictions." The Desktop CLI-equivalents row for `--agent` says the same and adds "The session runs on the model in the model picker." — [sub-agents](https://code.claude.com/docs/en/sub-agents#invoke-subagents-explicitly); [desktop](https://code.claude.com/docs/en/desktop)
- Agent view: "To set defaults for every session you dispatch from agent view, pass any of `--permission-mode`, `--model`, `--effort`, or `--agent` when opening it" — [agent-view](https://code.claude.com/docs/en/agent-view#dispatch-defaults)
- `--bg` can be combined "with `--agent` to run a specific subagent" — [cli-reference](https://code.claude.com/docs/en/cli-reference#cli-flags)
- Changelog: "Updated --resume to re-use --agent value specified in previous conversation by default" (v2.0.x era). v2.1.334 "Fixed a branch made with `/branch` under `--agent` losing the agent when resumed". "Fixed `/compact` … in sessions started with `--agent` summarizing under the default system prompt" — [changelog](https://code.claude.com/docs/en/changelog)

### Inferences
- Users of the plugin have to start sessions with `claude --agent product-team:po`, or put `agent` in their own settings. There is no in-session toggle to tell them about.

### Gaps
- No documented way to change the main agent of a running session.

## 3. A plugin's own root `settings.json` and the deprecation of its `agent` key

### Takeaway
The current plugin docs no longer document a root `settings.json` at all. It is absent from the component default-locations table and from the components and manifest pages. The only official trace is the changelog: v2.1.49 "Plugins can ship `settings.json` for default configuration", and **v2.1.323** "Deprecated a plugin's `agent` setting: it still applies, and now warns at startup, in `claude plugin list` and in `claude plugin validate`". The replacement the validator names, `agent` in the user's own settings or `--agent`, matches what the settings and sub-agents docs describe. No doc page carries the validator's exact sentence.

### Cited Findings
- Changelog v2.1.49: "Plugins can ship `settings.json` for default configuration" — [changelog](https://code.claude.com/docs/en/changelog)
- Changelog v2.1.323: "Deprecated a plugin's `agent` setting: it still applies, and now warns at startup, in `claude plugin list` and in `claude plugin validate`" — [changelog](https://code.claude.com/docs/en/changelog)
- Changelog v2.1.311: "Fixed Cowork cloud sessions losing their connectors and most tools after a restart when a plugin or your settings named an `agent`; Cowork cloud sessions now ignore that setting" — [changelog](https://code.claude.com/docs/en/changelog)
- The manifest reference's "Default location" table lists Manifest, Skills, Commands, Agents, Hooks (`hooks/hooks.json`), MCP (`.mcp.json`), LSP (`.lsp.json`), Output styles, Workflows, Themes, Monitors (`monitors/monitors.json`) and Executables (`bin/`). There is **no `settings.json` row** — [plugins/manifest-reference](https://code.claude.com/docs/en/plugins/manifest-reference)
- The settings precedence stack (managed, command line, local, project, user) has no plugin level — [settings](https://code.claude.com/docs/en/settings#settings-precedence)
- Related lock-down: `strictPluginOnlyCustomization.agents` stops loading agents from `~/.claude/agents/`, `.claude/agents/` and `--add-dir`, but keeps "agents from plugins" — [settings-reference](https://code.claude.com/docs/en/settings-reference#strictpluginonlycustomization-agents)

### Inferences
- The docs give a plugin no supported, non-deprecated way to make its own agent the session's main thread by default. Choosing the main agent is left to the user (their settings or `--agent`) or to the project (committed `.claude/settings.json`).
- Moving `{"agent":"product-team:po"}` from the plugin into a project `.claude/settings.json` that the team commits is the documented way to get the same "default for this repo" behaviour. Section 1 quotes the text: "To make a subagent the default for sessions in a project, set `agent` in `.claude/settings.json`".
- The plugin `settings.json` mechanism itself (other keys) appears to be undocumented now. Build on it with caution.

### Gaps
- No doc page states which other keys a plugin `settings.json` supports, or whether keys other than `agent` are also deprecated. The plugins-reference / components / manifest pages are silent.
- The exact validator wording ("Tell people to set `agent` in their own settings or pass --agent") appears in no doc page fetched. It is only in the CLI, and the changelog entry backs it.
- No removal version is given. The changelog says only that it "still applies".

## 4. Alternatives for giving a session a role, and what the docs recommend for personas and orchestrators

### Takeaway
The output-styles page has the docs' only explicit "role" mapping: "Every response in a certain voice … or Claude in a different role → An output style". Plugins can ship output styles. With `force-for-plugin: true` a style applies automatically whenever the plugin is enabled. That is the only documented, non-deprecated way for a plugin to change the main conversation's instructions automatically. The other mechanisms each have a distinct job:
- CLAUDE.md: project knowledge.
- Skills: task procedures.
- Hooks, including SessionStart `additionalContext`: guaranteed actions and context injection.
- `--append-system-prompt`: appends text at launch.
- `--agent` / `agent`: replaces the prompt and restricts tools and model.

No page recommends one of these specifically for plugin "orchestrator" agents.

### Cited Findings
- Output-styles feature table: "Every response in a certain voice, length, or format, or Claude in a different role | An output style | It applies to the whole session, and you switch styles with one command". Also "CLAUDE.md … what Claude should know"; "skill … Instructions for one kind of task"; "hook … Something to happen every time without exception"; "subagent … A helper with its own instructions, model, and tools for a focused task … returns a summary"; "`--append-system-prompt` … It appends to the system prompt without removing anything" — [output-styles](https://code.claude.com/docs/en/output-styles#choose-between-an-output-style-and-other-features)
- "An output style gives Claude instructions to follow. It doesn't guarantee that something always happens or never happens." — [output-styles](https://code.claude.com/docs/en/output-styles)
- `force-for-plugin`: "Plugin output styles only. Set to `true` to apply this style automatically whenever the plugin is enabled. Overrides the user's `outputStyle` setting. If multiple enabled plugins set this, Claude Code uses the first one loaded. Default: `false`" — [output-styles](https://code.claude.com/docs/en/output-styles)
- `keep-coding-instructions`: custom styles drop Claude Code's software-engineering instruction section unless it is `true`. That section exists only in the full system prompt — [output-styles](https://code.claude.com/docs/en/output-styles#how-output-styles-work)
- "Output styles apply to the main conversation and to a fork … Other subagents run their own system prompt, so styles don't change how they respond." — [output-styles](https://code.claude.com/docs/en/output-styles#how-output-styles-work)
- Plugins ship styles in `output-styles/<name>.md`. They appear in `/output-style` as `<plugin>:<name>` (manifest key `outputStyles`) — [plugins/components](https://code.claude.com/docs/en/plugins/components#themes-and-output-styles)
- `--system-prompt` / `--system-prompt-file` replace the prompt. `--append-system-prompt` / `--append-system-prompt-file` append to it. They are launch-time flags and also work interactively — [cli-reference](https://code.claude.com/docs/en/cli-reference#system-prompt-flags)
- Hook `additionalContext` is wrapped in a system reminder and inserted "into the conversation at the point where the hook fired". Values are capped at 10,000 characters — [hooks](https://code.claude.com/docs/en/hooks)
- sub-agents: "Consider Skills instead when you want reusable prompts or workflows that run in the main conversation context rather than isolated subagent context." — [sub-agents](https://code.claude.com/docs/en/sub-agents#choose-between-subagents-and-main-conversation)
- An agent running as the main thread "can spawn subagents using the Agent tool". `Agent(type1, type2)` in `tools` restricts which subagents it may spawn. This is the documented orchestrator pattern for a main-thread agent — [sub-agents](https://code.claude.com/docs/en/sub-agents#available-tools)
- Plugin agents can't set `hooks`/`mcpServers`. "If you're the plugin's author, ship the hooks in the plugin's `hooks/hooks.json` and the MCP servers in its `.mcp.json` instead. They apply whenever the plugin is enabled rather than only inside the subagent." — [sub-agents](https://code.claude.com/docs/en/sub-agents#choose-the-subagent-scope)

### Inferences
- For a plugin that wants its persona on by default without a deprecated key, there are two documented options:
  - (a) A `force-for-plugin` output style. It is additive to the system prompt, keeps Claude Code's prompt with `keep-coding-instructions: true`, and keeps the full tool set, but cannot restrict tools or set the model.
  - (b) A SessionStart hook that injects `additionalContext`.
- Both are soft (instruction-following). Only `--agent` / `agent` gives tool and model restriction plus `Agent(type)` allowlisting, and the docs place that choice with the user or project.
- A user-invoked skill (e.g. `/product-team:po`) is the documented "workflow in the main conversation" mechanism. It suits opt-in activation.

### Gaps
- No doc page addresses plugin "personas" or "orchestrator agents" as a named use case, or recommends a pattern for them.
- No doc compares `force-for-plugin` output styles with the deprecated plugin `agent` setting.

## 5. User-scope vs project-scope plugin install interacting with a main-agent setting

### Takeaway
The docs describe install scopes (user → `enabledPlugins` in `~/.claude/settings.json`; project → committed `.claude/settings.json`, with each collaborator still installing). They also describe `agent` as an any-file setting with normal precedence. No page discusses how a plugin's install scope interacts with a plugin-set main agent.

### Cited Findings
- "User scope: the plugin is enabled for you in every project on this machine. The entry goes in `enabledPlugins` in `~/.claude/settings.json`." "Project scope: … The entry goes in `.claude/settings.json`, which you commit. Committing that entry turns the plugin on for your collaborators but doesn't download it to their machines. Each collaborator also runs `claude plugin install <name>@<marketplace> --scope project` once per clone" — [plugins/install](https://code.claude.com/docs/en/plugins/install#choose-an-install-scope)
- "If you set a plugin to `false` in `~/.claude/settings.json` and it still loads, a `true` in a higher-precedence source is overriding it" (project, local, cli flag or managed) — [plugins/loading](https://code.claude.com/docs/en/plugins/loading)
- Project `.claude/settings.json` is shared: "Commit `.claude/settings.json` so everyone who clones the repository gets the same permissions, hooks, and plugin settings. Each teammate can still override it for themselves in their own `.claude/settings.local.json`" — [settings](https://code.claude.com/docs/en/settings)
- In Anthropic-hosted sessions with several repositories, Claude Code "reads only the `enabledPlugins` and `extraKnownMarketplaces` keys from each repository's `.claude/settings.json`", so a project `agent` key would not apply there — [settings](https://code.claude.com/docs/en/settings)

### Inferences
- A plugin-shipped `agent` default (deprecated) would have hijacked the main thread wherever the plugin was enabled. With a user-scope install, that is every project. This plausibly motivates the deprecation, but no doc says so.
- The documented, scope-correct replacements:
  - Project-wide default: commit `"agent": "product-team:po"` alongside `enabledPlugins` in the project's `.claude/settings.json`. Teammates can override it in `settings.local.json`.
  - Personal everywhere: `~/.claude/settings.json`.
  - Ad hoc: `claude --agent product-team:po`.
- If the plugin is not installed, the `agent` name won't resolve. The docs do not describe what happens then (see Gaps).

### Gaps
- No doc covers what happens when `agent` names an agent from a plugin that is not installed or not enabled.
- No doc explains the rationale for deprecating the plugin `agent` key, or any interaction with install scope.
