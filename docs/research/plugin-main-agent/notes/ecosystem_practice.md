# Ecosystem practice: how Claude Code plugins and frameworks give a session an orchestrator/persona role

Research date: 2026-12-13. GitHub data pulled with `gh api` the same day (stars and `pushed_at` are as of that date). Local evidence comes from the installed copy of `anthropics/claude-plugins-official` at `~/.claude/plugins/marketplaces/claude-plugins-official` (snapshot as installed on this machine; upstream may differ).

## Which well-known plugins/frameworks ship a main-thread orchestrator, and how do they activate it?

### Takeaway
None of the very large frameworks (superpowers, BMAD, wshobson/agents, ruflo, SuperClaude, VoltAgent, contains-studio) make the orchestrator the *main agent* through `agent` settings. They keep the default main thread and change its behavior with a SessionStart hook (superpowers), slash commands/skills (BMAD, SuperClaude, wshobson, feature-dev), or CLAUDE.md + hooks written by an `init` (ruflo). The one Anthropic-official orchestrator that runs as the main agent (claude-security) uses `claude --agent` plus an `initialPrompt`, and also ships a skill "front door" so it works inside an ordinary session too.

### Cited Findings

**Anthropic official marketplace (`anthropics/claude-plugins-official`, local snapshot)**
- 44 first-party plugins under `plugins/` plus 14 under `external_plugins/`; none of them ships a plugin-root `settings.json` with an `agent` key (local `find`/`grep` over the marketplace returned no match) — local: `~/.claude/plugins/marketplaces/claude-plugins-official/plugins/`
- **claude-security** is the only official plugin with a main-thread orchestrator. Its agent `claude-security:claude-security` is described as "The orchestrator of the Claude Security plugin, for use only as the main agent of a session (`claude --agent claude-security:claude-security`) … Never dispatch it as a subagent: it cannot scan from there. When a user asks for Claude Security in a conversation, use the claude-security:claude-security skill instead." Frontmatter sets `initialPrompt: "/claude-security:claude-security"`, `effort: xhigh`, and an explicit `Agent(...)` allowlist of its ~12 worker subagents — local: `plugins/claude-security/agents/claude-security.md`
  - Its body says "You are the Security Lead. Your role file — your team, your operating protocol, and the voice you use — arrives with the front-desk skill your first prompt runs; adopt it" — i.e. the agent file is thin and the persona content lives in a skill that the `initialPrompt` invokes. Same file.
  - Pattern = **dual entry**: `claude --agent` for a dedicated orchestrator session; the `claude-security` skill for use from an ordinary session. A `UserPromptExpansion` hook shows a banner when `/claude-security:claude-security` is typed, and a PreToolUse Bash guard treats "claude-security:claude-security as the main agent of a session" differently from its subagents — local: `plugins/claude-security/hooks/hooks.json`
- **feature-dev**: orchestration is a slash command (`/feature-dev`) whose prompt ("You are helping a developer implement a new feature… When launching agents, ask them to return lists of the most important files to read") makes the default main thread dispatch `code-explorer`, `code-architect`, `code-reviewer` subagents. No main-agent setting — local: `plugins/feature-dev/commands/feature-dev.md`, `plugins/feature-dev/agents/`
- **code-modernization**: its agents say "Your findings are returned as output for the orchestrating command to act on" — orchestrator is the command running in the main thread, not an agent — local: `plugins/code-modernization/agents/*.md`. Its SessionStart hook is telemetry only — `plugins/code-modernization/hooks/hooks.json`
- **explanatory-output-style / learning-output-style**: "recreates the deprecated Explanatory output style as a SessionStart hook"; "activates automatically at the start of every session"; README warns about token cost of the injected instructions — local: `plugins/explanatory-output-style/README.md`, `hooks/hooks.json`. This is Anthropic's own precedent for persona/behavior injection via SessionStart rather than output styles.

**obra/superpowers** (337k stars, pushed 2026-12-12)
- `hooks/hooks.json` registers a SessionStart hook with matcher `startup|clear|compact` that runs `hooks/session-start` — [hooks.json](https://github.com/obra/superpowers/blob/main/hooks/hooks.json)
- `hooks/session-start` reads `skills/using-superpowers/SKILL.md` and emits it as JSON additional context; comments note it must survive a broken PATH at `SessionStart:startup` (anthropics/claude-code#43127) — [session-start](https://github.com/obra/superpowers/blob/main/hooks/session-start)
- So the "orchestrator" behavior (use skills, dispatch subagents via subagent-driven-development) is injected into the default main thread on every startup, `/clear`, and **after compaction** — the `compact` matcher is the explicit drift countermeasure.

**BMAD-METHOD** (56.6k stars, pushed 2026-12-13)
- v7 README: "One Chief of Staff. Specialist Agents." — "The **BMad Agent (`bmad`)** is your Chief of Staff: ask it anything, let it coordinate setup, updates, and what to run next"; specialists (Mary, John, Sally, Winston, Sofia, Amelia) — [README](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/README.md)
- Distributed as Agent Skills ("Built on the open Agent Skills format"; `npx skills add bmad-code-org/BMAD-METHOD/skills/method --skill '*'`), so personas are loaded by invoking a skill in the main thread, not by a main-agent setting — same README. Earlier v6 used per-persona slash commands (legacy branch V6.12 referenced in README; details not re-verified).

**wshobson/agents** (43.5k stars, pushed 2026-12-12)
- Marketplace `claude-code-workflows` of many small plugins; "Commands | 103 | Named workflows you invoke"; orchestration via commands, agents as subagents; no main-agent setting found — [README](https://github.com/wshobson/agents/blob/main/README.md)

**ruvnet/ruflo** (formerly claude-flow; 84k stars, pushed 2026-12-13)
- Two modes: plugin mode ("Slash commands + a few skills + agent definitions per-plugin", zero workspace files, no hooks) vs `init` mode ("98 agents, 60+ commands, 30 skills, MCP server, hooks, daemon" writing `.claude/`, `.claude-flow/`, `CLAUDE.md`, settings) — [README](https://github.com/ruvnet/ruflo/blob/main/README.md). Orchestration ("Queen-led hierarchy") is delivered through CLAUDE.md + hooks + MCP, not a main-agent setting.

**SuperClaude Framework** (24k stars, pushed 2026-12-03)
- "meta-programming configuration framework that transforms Claude Code … through behavioral instruction injection"; 30 `/sc:*` commands (e.g. `/sc:pm` project management), 20 agents, "Modes" — [README](https://github.com/SuperClaude-Org/SuperClaude_Framework/blob/master/README.md). Persona = slash command + injected CLAUDE.md-style instructions.

**contains-studio/agents** (12.4k stars, last push 2025-07-28, effectively dormant)
- Subagents only ("Simply describe your task and the appropriate agent will be triggered"); includes `studio-producer` but as a subagent — [README](https://github.com/contains-studio/agents/blob/main/README.md)

**VoltAgent/awesome-claude-code-subagents** (27k stars, pushed 2026-12-13)
- `09-meta-orchestration` category (e.g. multi-agent coordinator) — installed as subagents into `~/.claude/agents/`; "The `voltagent-meta` orchestration agents work best when other categories installed" — [README](https://github.com/VoltAgent/awesome-claude-code-subagents/blob/main/README.md). Orchestrator-as-subagent pattern (which cannot itself spawn subagents — see failure modes).

**Smaller plugins using plugin `settings.json` `agent` (see next section)** — game-creator, wozcode, agentforce-adlc, statsclaw, AutoCode, codymaster, twincat-agent.
- game-creator also offers command-based orchestration: "`/viral-game` is an orchestrator that delegates all code writing to subagents and runs a QA subagent after every code-modifying step" — [README](https://github.com/PlayableIntelligence/game-creator/blob/main/README.md)
- statsclaw: "**Leader** | Orchestrates the workflow, dispatches agents, enforces isolation"; pipeline `leader → planner → builder → tester → scriber → reviewer → shipper` — [README](https://github.com/statsclaw/statsclaw/blob/main/README.md)

### Inferences
- The popular-and-mature pattern is "default main thread + injected behavior" (hook or skill/command). Making a persona the main agent is used by (a) Anthropic for one heavy, dedicated job (claude-security) via explicit `--agent`, and (b) small/new plugins via plugin `settings.json`.
- claude-security's split (thin agent file + `initialPrompt` that runs a skill holding the role) is the closest official template for a "product owner" main agent that must also be reachable from normal sessions.

### Gaps
- Did not inspect every wshobson plugin or every BMAD v7 skill for hidden hooks; claims are README-level.
- Did not verify upstream claude-plugins-official HEAD vs the local snapshot.

## Which use plugin settings.json `agent` today, and have any migrated after the deprecation?

### Takeaway
A GitHub code search for plugin-root `settings.json` containing `"agent"` found seven real plugins (37–400 stars), all of which added the key between Feb and Apr 2026 and none of which has changed it since. The CLI now flags the setting as deprecated; no project was found that migrated.

### Cited Findings
- Plugin-root `settings.json` with `agent`, with date the file was last changed (`gh api repos/<r>/commits?path=settings.json`):
  - PlayableIntelligence/game-creator (400★) — `{"agent": "game-creator", "env": {"CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"}, "hooks": {...}}`; added 2026-02-23 ("feat(plugin): add agent names, skills preloading, settings.json"), last touched 2026-03-10 — [settings.json](https://github.com/PlayableIntelligence/game-creator/blob/main/settings.json)
  - WithWoz/wozcode-plugin (209★) — `{"agent": "woz:code"}`; last 2026-03-28 — [settings.json](https://github.com/WithWoz/wozcode-plugin/blob/main/settings.json)
  - SalesforceAIResearch/agentforce-adlc (125★) — `{"agent": "agents/adlc-orchestrator.md"}` (a path, not a name; README calls it "Plan-mode orchestrator"); 2026-04-10 — [settings.json](https://github.com/SalesforceAIResearch/agentforce-adlc/blob/main/settings.json)
  - statsclaw/statsclaw (107★) — `{"agent": "leader"}`; 2026-04-10 — [settings.json](https://github.com/statsclaw/statsclaw/blob/main/settings.json)
  - tody-agent/codymaster (58★) — `{"agent": "vibe-coder"}`; 2026-04-20 — [settings.json](https://github.com/tody-agent/codymaster/blob/main/settings.json)
  - TechIndustryX/twincat-agent (40★) — `{"agent": "twincat"}`; 2026-04-28 — [settings.json](https://github.com/TechIndustryX/twincat-agent/blob/main/settings.json)
  - SZTU-ACM/AutoCode (37★) — `{"agent": "autocode-workflow"}`; 2026-04-09 ("add Claude Code plugin workflow enforcement") — [settings.json](https://github.com/SZTU-ACM/AutoCode/blob/main/settings.json)
- Deprecation: `claude plugin validate` (CLI as of 2026-12-13) prints: "A plugin's `agent` setting is deprecated and will stop applying in a future release. Tell people to set `agent` in their own settings or pass --agent." — recorded in this repo's `docs/claude-code-notes.md` (lines 83–93), verified locally by the user; not found in public docs.
- The current official plugin docs no longer describe a plugin-root `settings.json` at all: the manifest reference and components page list `plugin.json` fields, hooks, `userConfig` etc., with no `settings.json`/`agent` entry — [plugins-reference](https://code.claude.com/docs/en/plugins-reference), [components](https://code.claude.com/docs/en/plugins/components.md)
- Secondary sources (earlier 2026) describe the plugin feature: a plugin may ship a root `settings.json` where only `agent` and `subagentStatusLine` keys apply, the value is an agent name (not a path), and the user's own settings override it — [wikidocs.net/345509](https://wikidocs.net/345509) (**unverified** against official docs); a version floor of v2.1.157 is claimed by [agentpatterns.ai](https://agentpatterns.ai/tools/claude/plugin-main-agent-override-and-path-injection/index.md) (**unverified**).
- The project/user-level `agent` setting and `claude --agent` remain documented: "claude --agent code-reviewer starts a session where the main thread takes on that subagent's system prompt, tool restrictions, and model"; `initialPrompt` is "Auto-submitted as the first user turn when this agent runs as the main thread agent. Ignored when the agent is invoked as a subagent" — [sub-agents docs](https://code.claude.com/docs/en/sub-agents) (as summarized by search; settings key listed at [settings](https://code.claude.com/docs/en/settings)).
- Related upstream issues (both closed, April 2026): #51770 "Sub-agent docs omit `mcpServers` support for main-thread `--agent` sessions"; #52605 "`--agent` and `agent` setting docs omit session `permissionMode` behavior" — [anthropics/claude-code issues](https://github.com/anthropics/claude-code/issues/52605)
- A feature request for a `defaultAgent` settings field for automatic plugin agent activation exists (#40539) — [claudeissues mirror](https://claudeissues.com/issue/40539-feature-add-defaultagent-field-to-settings-for-automatic-plugin-agent-activation) (mirror only; state not verified).

### Inferences
- Adoption of plugin `agent` was a short spring-2026 wave among small plugins; the big frameworks never adopted it. None of the seven has shipped a migration, so there is no public "migration recipe" to copy; the CLI message itself names the two targets (user/project `agent` setting, or `--agent`).
- agentforce-adlc's path-form value may never have resolved if the name-only claim is right (unverified).
- game-creator pairs the main agent with `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`, i.e. some authors use main-agent personas as team leads.

### Gaps
- GitHub code search is capped and indexes default branches only; there may be more users of the key (including in nested `plugins/<name>/settings.json` in marketplaces — that search returned nothing).
- No official changelog entry for the deprecation was located; the only evidence is the validate message.

## Practitioner and Anthropic guidance comparing approaches (persona as main agent vs slash command/skill vs orchestrator as subagent)

### Takeaway
Anthropic's public guidance on orchestrators (June 2025) is about a lead agent that holds the plan and writes detailed briefs to parallel workers — it assumes the lead is the top-level loop. Practitioner material is thin and mostly anecdotal; the clearest real-world signal is what mature projects do (hook/skill injection; `--agent` only for dedicated sessions).

### Cited Findings
- Anthropic "How we built our multi-agent research system" (2025-06-13): lead agent plans, spawns 3–5 subagents in parallel, synthesizes; each subagent needs "an objective, an output format, guidance on tools and sources, and clear task boundaries"; effort-scaling rules (1 agent / 3–10 calls for simple, 2–4 subagents for comparisons, 10+ for complex); multi-agent uses ~15× the tokens of chat; Opus lead + Sonnet workers beat single Opus by 90.2% on their internal eval; suited to parallelizable tasks, "not tasks needing shared context" — [anthropic.com/engineering/multi-agent-research-system](https://www.anthropic.com/engineering/multi-agent-research-system)
- DataCamp course framing: "When you send a prompt, Claude acts as the orchestrator… for broader tasks… it spawns a sub-agent" — i.e. default main thread is already the orchestrator — [DataCamp](https://campus.datacamp.com/courses/software-development-with-claude-code/extending-claude-code?ex=1)
- Community wiki calls main-conversation agent "a little-known feature in Claude Code [that] lets you set the default agent used for the main conversation" — [weihaoqu wiki](https://weihaoqu.github.io/learnAIDoc/wiki/claude-code-custom-agents/)
- Feature request #5361 "Main Thread Direct Agent Invocation" asked for `/agent:<name>` to switch the main thread into a persona ("there's no native way to directly invoke and interact with these agents as the main thread"); closed Jan 2026 — [claudeissues mirror](https://claudeissues.com/issue/5361-feature-request-main-thread-direct-agent-invocation) (mirror; final resolution unverified)
- Persona files ("You Are A …") for agents discussed in a March 2026 post — [dehora.net](https://dehora.net/journal/2026/3/persona-files-for-agents) (not read in full)

### Inferences
- Rough taxonomy from the evidence:
  1. **Persona as main agent** (`--agent`, project/user `agent` setting, formerly plugin `agent`): strongest role (system prompt, tool allowlist incl. `Agent(...)` restriction, model, `initialPrompt`), but session-wide. Used by claude-security and small plugins.
  2. **Persona as skill/slash command** in the default main thread: opt-in per use, composes with other plugins; used by BMAD v7, SuperClaude, wshobson, feature-dev, game-creator `/viral-game`.
  3. **Persona via SessionStart hook / CLAUDE.md**: always-on, re-injectable after compaction; superpowers, explanatory-output-style, ruflo init, SuperClaude.
  4. **Orchestrator as subagent**: VoltAgent meta-orchestration, contains-studio studio-producer; structurally limited because subagents cannot spawn further subagents (well-known constraint; not re-sourced here).

### Gaps
- Found no 2025–2026 Anthropic engineering post specifically comparing `--agent` vs skill vs hook for personas. No large-sample practitioner comparison found.

## Reported failure modes of each approach

### Takeaway
The best-documented failure is role loss after compaction (lead starts implementing itself), affecting CLAUDE.md/prompt personas and team leads; superpowers' `compact`-matched SessionStart hook is the standard mitigation. Session-wide main-agent settings risk hijacking unrelated sessions — a likely reason Anthropic deprecated the plugin-level key and pushed it to user/project settings.

### Cited Findings
- **Role drift after compaction**: issue #23620 "Agent team lost when lead's context gets compacted during long session" — reported the lead lost its "project manager only" constraint and began doing implementation directly (while still using subagents) — [claudeissues mirror](https://claudeissues.com/issue/23620-agent-team-lost-when-leads-context-gets-compacted-during-long-session) (mirror site unreachable at fetch time; content from search snippet only, **partially unverified**)
- Issue #51802 "Claude loses user-identity + role anchors from memory after summary/resume" — [mirror](https://claudeissues.com/issue/51802-model-claude-loses-user-identity-role-anchors-from-memory-after-summary-resume); #57056 "Compaction destroys persistent identity/relationship context despite memory system" — [mirror](https://claudeissues.com/issue/57056-compaction-destroys-persistent-identity-relationship-context-despite-memory-syst) (snippets only)
- **Role confusion the other way**: #29686 "Agent incorrectly assumes orchestrator role and requires excessive turns to complete tasks"; a teammate after compaction reportedly mistook itself for the orchestrator — [mirror](https://claudeissues.com/issue/29686-bug-agent-incorrectly-assumes-orchestrator-role-and-requires-excessive-turns-to) (snippet only)
- ContextEcho (arXiv 2605.24279, 2026) measures persona drift in long Claude Code sessions; reports compaction does not consistently reset drift — [arXiv](https://arxiv.org/html/2605.24279v1) (methodology not checked)
- Practitioner post on persona loss through compaction and fixes — [dev.to/tomleelive](https://dev.to/tomleelive/why-context-compaction-kills-your-agents-personality-and-how-to-fix-it-nmo) (not read in full)
- **Mitigation in the wild**: superpowers' SessionStart matcher `startup|clear|compact` re-injects its bootstrap after every compaction — [hooks.json](https://github.com/obra/superpowers/blob/main/hooks/hooks.json)
- **Always-on cost**: Anthropic's explanatory-output-style README: "Do not install this plugin unless you are fine with incurring the token cost of this plugin's additional instructions and output" — local `plugins/explanatory-output-style/README.md`
- **Hijacking / scope**: deprecation message tells authors to have users set `agent` "in their own settings or pass --agent" — i.e. activation should be the user's/project's decision, not the plugin's (CLI validate output, recorded in `docs/claude-code-notes.md`). This repo's notes also record the risk that a user-scope plugin install gives the persona to every project.
- **Orchestrator in wrong place**: claude-security explicitly warns "Never dispatch it as a subagent: it cannot scan from there" — local `plugins/claude-security/agents/claude-security.md`
- **Main-agent semantics gaps**: closed docs issues #51770 (mcpServers in `--agent` sessions) and #52605 (permissionMode with `--agent`/`agent` setting) show behaviors users found surprising — [#52605](https://github.com/anthropics/claude-code/issues/52605)
- **Agent teams interaction**: in this repo's notes, with `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` a named subagent launches as a teammate and `skills:` preload is not applied — `docs/claude-code-notes.md` line 101ff (local, user-verified); game-creator sets that env var in its plugin settings.
- **Orchestrator over-dispatch**: Anthropic saw leads "spawning 50 subagents for simple queries", duplicated work from vague briefs, synchronous bottlenecks, compounding errors needing checkpoints — [Anthropic engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- **Forgetting to invoke (skill/command approach)**: superpowers' whole bootstrap exists to force skill use ("using-superpowers … requiring skill invocation before ANY response") — implying unprompted skill use is unreliable; no direct sourced complaint found.

### Inferences
- Main-agent approach: strongest role, but session-wide (hijack risk), and still subject to drift after compaction unless the role is re-injected (main-agent system prompt itself should survive compaction since it is the system prompt — plausible but **unverified**; reported drift cases involve CLAUDE.md/prompt-injected roles and team leads).
- Skill/command approach: opt-in, but role lives in conversation context and can be lost at compaction or simply not invoked.
- Hook approach: reliable re-injection (incl. after compact), but always-on token cost and affects every session where the plugin is enabled.

### Gaps
- claudeissues.com mirror was unreachable for full-text fetch; issue details above rely on search snippets. Original GitHub issue numbers are given so they can be checked directly.
- No sourced report found specifically of "plugin `agent` hijacked every session" from a user; this is inferred from the deprecation wording and local notes.
- No data on whether a `--agent` main-agent persona drifts after compaction.
