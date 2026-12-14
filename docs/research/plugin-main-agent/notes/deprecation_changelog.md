# Deprecation of the `agent` key in a plugin's own settings.json: timeline, rationale, replacement

Research date: 2026-12-13. Sources: the Claude Code CHANGELOG (raw, fetched 2026-12-13, top entry 2.1.346), npm registry publish times for `@anthropic-ai/claude-code` (the changelog has no dates, so all dates below are npm publish timestamps), live docs at code.claude.com, Wayback Machine snapshots of the docs, GitHub issues in anthropics/claude-code (via `gh`), and strings in the installed Claude Code 2.1.346 binary.

## Q1: Which versions introduced plugin settings.json with `agent`, and which deprecated it? (timeline with exact changelog lines)

### Takeaway
The main-thread `agent` setting and `--agent` arrived in 2.0.59 (2025-12-04). Plugins gained a root `settings.json` in 2.1.49 (2026-02-19), and at first `agent` was the only key it supported. The plugin `agent` key was deprecated in 2.1.323 (2026-11-12). It still applies but now warns. No removal version has been announced.

### Cited Findings
Timeline (version, npm publish date, exact changelog line):
- **2.0.59 (2025-12-04)**: "Added `agent` setting to configure main thread with a specific agent's system prompt, tool restrictions, and model" and "Added --agent CLI flag to override the agent setting for the current session". [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md); [npm registry](https://registry.npmjs.org/@anthropic-ai/claude-code)
- **2.1.32 (2026-02-05)**: "Updated --resume to re-use --agent value specified in previous conversation by default." [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- **2.1.49 (2026-02-19)**: "Plugins can ship `settings.json` for default configuration". [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
  - Docs at that time described the component like this: "Settings | `settings.json` | Default configuration applied when the plugin is enabled. Only `agent` settings are currently supported". This text is quoted in a verification comment on [issue #27026](https://github.com/anthropics/claude-code/issues/27026), dated 2026-02-19.
- **2.1.157 (2026-05-29)**: "`claude agents`: the `agent` field in `settings.json` is now honored for dispatched sessions, with `--agent <name>` to override it". [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- **By about June 2026**, plugin settings.json supported two keys, `agent` and `subagentStatusLine`. [Issue #65513](https://github.com/anthropics/claude-code/issues/65513) (2026-06-04) quotes the plugin docs: "Currently, only the `agent` and `subagentStatusLine` keys are supported. [...] Unknown keys are silently ignored."
- **2.1.311 (2026-10-26)**: "Fixed Cowork cloud sessions losing their connectors and most tools after a restart when a plugin or your settings named an `agent`; Cowork cloud sessions now ignore that setting". [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- **2.1.319**: the fix for `${CLAUDE_PLUGIN_ROOT}` in plugin-shipped `subagentStatusLine`. The changelog line is "Fixed `${CLAUDE_PLUGIN_ROOT}` not being substituted in a plugin-provided `subagentStatusLine` command…". [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md); [issue #81320](https://github.com/anthropics/claude-code/issues/81320)
- **Docs as of about 2026-10-30 to 2026-11-02** (Wayback snapshots), before the deprecation:
  - The "Default settings" section read: "add a settings.json at the plugin root, or put the same object inline in the settings manifest key. Two keys take effect, agent and subagentStatusLine, and every other key is dropped. Set agent to run one of the plugin's own agents as the main thread…"
  - It set out these precedence rules: "plugin defaults are the lowest layer, so a user's own agent in ~/.claude/settings.json overrides yours" and "Two plugins set the same key: the value from the plugin loaded last applies". [Wayback: plugins/components, 2026-11-02](http://web.archive.org/web/20261102021327/https://code.claude.com/docs/en/plugins/components)
  - The manifest reference described the `settings` key as: "Settings Claude Code applies while the plugin is enabled. Only agent and subagentStatusLine take effect". [Wayback: plugins-reference, 2026-10-30](http://web.archive.org/web/20261030142532/https://code.claude.com/docs/en/plugins-reference)
- **2.1.323 (2026-11-12), the deprecation**: "Deprecated a plugin's `agent` setting: it still applies, and now warns at startup, in `claude plugin list` and in `claude plugin validate`". The same release also has "Removed the `subagentStatusLine` setting: subagent rows always use the default look, and settings files that still hold the key load as before". [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md); [npm registry](https://registry.npmjs.org/@anthropic-ai/claude-code)
- **Through 2.1.346 (2026-12-11)**, the newest changelog entry: no later changelog line mentions the plugin `agent` setting again. I searched the full changelog for "agent` setting", "plugin", "deprecat" and "--agent". [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- **Current docs (fetched 2026-12-13)** no longer document plugin `settings.json` at all:
  - The live "Add components to a plugin" page and the plugins reference have no "Default settings" / settings.json section. [plugins/components](https://code.claude.com/docs/en/plugins/components.md); [plugins-reference](https://code.claude.com/docs/en/plugins-reference.md)
  - The errors index maps the warnings to the user-level setting: "`Plugin "<name>" set this session's agent` / ``A plugin's `agent` setting is deprecated`` → [`agent` setting](settings-reference#agent)". [errors](https://code.claude.com/docs/en/errors.md)

### Inferences
- The `subagentStatusLine` key was removed in the same release (2.1.323). With `agent` deprecated, a plugin's settings.json has no non-deprecated key left. The whole plugin-settings.json mechanism looks on its way out, not just this one key. This is inferred, not stated.
- The docs removed the "Default settings" section rather than adding a deprecation note. Anthropic seems to treat plugin-level `agent` as unsupported for new work. (Inference.)

### Gaps
- No exact removal date is published for the docs section. It existed on 2026-11-02 and is gone on 2026-12-13.
- The changelog has no dates, so all dates come from npm publish times.

## Q2: What reason does Anthropic give?

### Takeaway
I found no published rationale. The changelog, docs, error index and CLI messages say only that the setting is deprecated, still applies for now, and what to do instead.

### Cited Findings
- The changelog line explains nothing beyond "it still applies, and now warns at startup, in `claude plugin list` and in `claude plugin validate`". [CHANGELOG 2.1.323](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- The docs' errors index only redirects to the user-level `agent` setting. [errors](https://code.claude.com/docs/en/errors.md); [settings-reference#agent](https://code.claude.com/docs/en/settings-reference.md)
- Related context that is not stated as the rationale:
  - Under the old design, a plugin enabled at user scope applies "in every project on this computer". [plugins overview](https://code.claude.com/docs/en/plugins.md)
  - The old design had last-loaded-wins precedence between plugins. [Wayback components](http://web.archive.org/web/20261102021327/https://code.claude.com/docs/en/plugins/components)
  - 2.1.311 fixed Cowork cloud sessions breaking "when a plugin or your settings named an `agent`", and made Cowork cloud ignore the setting. [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
  - The startup notice names the specific plugin: "Plugin "<name>" set this session's agent". The emphasis is on a plugin silently taking over the session's main agent. [installed Claude Code 2.1.346 binary strings; docs errors index](https://code.claude.com/docs/en/errors.md)
  - Docs say plugin subagents already have security restrictions: "For security reasons, plugin subagents don't support the `hooks`, `mcpServers`, or `permissionMode` frontmatter fields." [sub-agents](https://code.claude.com/docs/en/sub-agents.md)

### Inferences
- Plausible motives, all unconfirmed:
  - (a) Surprise and hijack. A user-scope plugin silently replaces the main thread's system prompt, tools and model in every session. The startup notice that names the plugin fits this.
  - (b) Precedence confusion. Several plugins can set `agent`, and the last one loaded wins.
  - (c) Cross-surface breakage, as in the 2.1.311 Cowork bug.
  - (d) A general narrowing of plugin settings.json, since `subagentStatusLine` was removed in the same release in favor of mods.
- Treat all four as speculation.

### Gaps
- No GitHub issue, staff comment, blog post or release note explaining "why" was found. Issue searches for "plugin agent setting deprecated", "plugin hijack main agent", "plugin default agent", "plugin sets agent", "plugin agent every session" and "agent setting plugin warning" returned nothing relevant.

## Q3: Is a removal version or date announced?

### Takeaway
No. Every source says only "a future release".

### Cited Findings
- The changelog says it "still applies". [CHANGELOG 2.1.323](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- The binary string reads: "A plugin's `agent` setting is deprecated and will stop applying in a future release." [Claude Code 2.1.346 binary, local `strings` extraction]
- The startup message reads: "Plugin "<name>" set this session's agent. That will stop working in a future release: set `agent` in your own settings or pass --agent." [Claude Code 2.1.346 binary, local `strings` extraction]

### Gaps
- No version number, date or timeline was found anywhere.

## Q4: GitHub issues/discussions about plugins taking over the main agent, user-scope problems, or per-project opt-in

### Takeaway
I found no public issue about plugins hijacking the main agent or asking for a per-project opt-in. The related issues are about expanding or fixing plugin settings.json, not restricting it.

### Cited Findings
- [#27026](https://github.com/anthropics/claude-code/issues/27026) (2026-02-20, closed), "[DOCS] Plugin documentation missing `settings.json` default-configuration component". It was resolved when the docs added the component: "Only `agent` settings are currently supported".
- [#65513](https://github.com/anthropics/claude-code/issues/65513) (2026-06-04, closed as inactive, no staff reply visible), "[FEATURE] Allow plugin settings.json to ship more default settings (at minimum permissions, env, statusLine)". It proposed "Defaults, not overrides… lowest precedence" and visibility at install time for sensitive keys. Anthropic did not act on it.
- [#81320](https://github.com/anthropics/claude-code/issues/81320) (2026-07-26, closed). `${CLAUDE_PLUGIN_ROOT}` did not resolve in plugin settings.json for `subagentStatusLine`. The bug was reproduced by collaborator `bcherny` and fixed in 2.1.319, per contributor `bpasero-ant`.
- [#51770](https://github.com/anthropics/claude-code/issues/51770) and [#52605](https://github.com/anthropics/claude-code/issues/52605) (April 2026) are documentation gaps for `--agent` and the `agent` setting (mcpServers, permissionMode). They are not about plugins.

### Gaps
- GitHub search was limited to `gh search issues` keyword queries. Discussions, Discord and internal sources were not searched. An issue with different wording may exist.

## Q5: The validator message's origin, and what Anthropic says to use instead

### Takeaway
The message comes from Claude Code itself, in `claude plugin validate`, added in 2.1.323. The replacement is the same `agent` key in the user's own settings files (user `~/.claude/settings.json`, project `.claude/settings.json` or local), or `claude --agent <plugin>:<agent>` per session.

### Cited Findings
- The 2.1.323 warnings cover startup, `claude plugin list` and `claude plugin validate`. [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- Strings in the 2.1.346 binary (local extraction):
  - "A plugin's `agent` setting is deprecated and will stop applying in a future release." This is the base message.
  - "Tell people to set `agent` in their own settings or pass --agent." This is the validator variant, written for plugin authors.
  - "To keep this plugin's agent as the default, set `agent` in your own settings or pass --agent." This is aimed at end users.
  - "Plugin "<name>" set this session's agent. That will stop working in a future release: set `agent` in your own settings or pass --agent." This is the startup notice.
  - Next to these: "subagentStatusLine is deprecated in favor of mods and will stop working in a future release".
- The replacement is documented in the user-level `agent` setting:
  - "Run the main thread as a named subagent… Scope: Any file… `--agent` takes precedence over this key for one session." [settings-reference#agent](https://code.claude.com/docs/en/settings-reference.md)
  - "To make a subagent the default for sessions in a project, set `agent` in `.claude/settings.json`… The CLI flag overrides the setting if both are present." [sub-agents](https://code.claude.com/docs/en/sub-agents.md)
  - Plugin agents use a scoped name: `claude --agent my-plugin:security-reviewer`. [sub-agents](https://code.claude.com/docs/en/sub-agents.md)
- Other main-thread agent changes in 2026:
  - 2.1.78: plugin-shipped agents gained `effort`, `maxTurns` and `disallowedTools` frontmatter.
  - `--agent <name>` can find plugin agents without the `plugin:` prefix (fixed in a later release).
  - Frontmatter `hooks:` and `mcpServers` apply to `--agent` main-thread sessions.
  - `initialPrompt` is "Ignored for plugin subagents".
  - Sources: [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md); [sub-agents](https://code.claude.com/docs/en/sub-agents.md)

### Inferences
- The project-scoped `.claude/settings.json` `agent` key is the documented per-project opt-in. It may be the intended replacement for plugins that want to be "the main agent" only in some repos. Anthropic states the replacement as "your own settings", not specifically project scope.

### Gaps
- The binary strings are my own extraction. No public document quotes the full validator sentence.
