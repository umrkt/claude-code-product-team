# Claude Code mechanisms for running a PO orchestrator outside the user's main session (as of 2026-12-14)

Scope note: all sources are official Anthropic docs at code.claude.com (fetched as `.md` on 2026-12-14) and the official CHANGELOG (latest entry at fetch time: v2.1.346). Docs pages are versionless; version numbers below come from the pages' own "Requires vX" notes or the CHANGELOG. "Inference" bullets are mine, not documented.

Options covered: (A) PO as a subagent of a CTO main session (nested subagents); (B) PO as an agent-team teammate; (C) PO as its own background session (`claude --agent product-team:po --bg` / agent view), messaged by the CTO session via cross-session `SendMessage`; (D) PO in a separate terminal / Remote Control session; (E) Projects (cloud "Project coordinator"); (F) scheduled tasks (cloud routines, Desktop tasks, `/loop`); (G) a Workflow script as orchestrator.

## Q1. Nested subagents: PO as a subagent dispatched by a CTO main session

### Takeaway
Technically possible since v2.1.219 (default depth 3: CTO main -> PO -> developer/reviewer -> one more layer), and nested subagents can use `isolation: worktree`. But a subagent PO loses `AskUserQuestion`, `EnterPlanMode`, `ScheduleWakeup` and `Workflow`; in the default background mode it also loses most other built-ins (Task tools etc.); every permission prompt bubbles up to the main session; and in an interactive terminal the PO's result only returns when all of its own children finish. It is a "one long turn that returns a summary", not a peer the user converses with.

### Cited Findings
- `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`: "Number of subagent layers allowed below the main conversation (default: 3). At the default, subagents can spawn their own subagents, and a subagent at the third layer can't spawn further; set `1` to turn nesting off. In v2.1.217 through v2.1.218, the default was 1 ... v2.1.219 raised the default to 3. Accepts a positive whole number ... the limit can be adjusted but not removed. Requires Claude Code v2.1.217 or later" — [env-vars](https://code.claude.com/docs/en/env-vars)
- CHANGELOG v2.1.219: "Subagents can now spawn nested subagents up to depth 3 by default (was 1)"; v2.1.217: "Changed subagents to no longer spawn nested subagents by default" — [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- "At the depth limit, Claude Code withholds the `Agent` tool from every subagent except a fork, so a subagent at the limit does its delegated work itself and returns one summary." — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- To let a subagent spawn, its definition must list `Agent` in `tools`; "The `Agent(agent_type)` allowlist syntax applies only to an agent running as the main thread with `claude --agent`. In a subagent definition ... any type list inside the parentheses is ignored." So a PO-as-subagent cannot be restricted to developer/reviewer/qa/researcher types by allowlist. — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Result routing: "Interactive terminal session: only the top-level subagent's summary returns to you, because a subagent that launches background subagents waits for their results before it finishes." "`claude -p` and the Agent SDK: the spawning subagent waits only for a foreground nested subagent. A background nested subagent reports to your main conversation if it outlasts the spawning subagent." — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Tools removed from EVERY subagent (even if listed in `tools`): `Agent` (at depth limit), `AskUserQuestion`, `EndConversation`, `EnterPlanMode`, `ExitPlanMode` (unless `permissionMode: plan`), `propose_skills`, `ScheduleWakeup`, `WaitForMcpServers`, `Workflow`. — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Second filter for background subagents (the default): they keep every MCP tool, `SubagentHandback`, and `Read, Grep, Glob, LSP, Bash, PowerShell, Edit, Write, NotebookEdit, WebFetch, WebSearch, TodoWrite, Skill, ToolSearch, EnterWorktree, ExitWorktree, Monitor, TaskStop, SendMessage, Artifact, ListPlugins, ListSkills, SearchPlugins, SearchSkills, REPL`. "Don't rely on other built-in tools in a background subagent: Claude Code removes most of them ... The removal reports no error". `Agent` follows only the first filter, so a background subagent keeps `Agent` above the depth limit. `ListAgents` is not kept by background subagents. — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Default mode: "With nothing configured, a subagent other than `web-fetch` that Claude spawns from your main conversation starts in the background." Fork mode is on by default; to let Claude wait, set `CLAUDE_CODE_FORK_SUBAGENT=0`. — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Permissions: "Background subagents surface every permission prompt in your main session ... names the subagent that is asking"; a session-lasting grant answered there applies "to the whole session, including your main conversation". Foreground: "Permission prompts are passed through to you as they come up." — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Plugin subagents ignore `hooks`, `mcpServers`, `permissionMode` frontmatter ("For security reasons"); `initialPrompt` also ignored for plugin subagents. — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Worktree: `isolation: worktree` frontmatter "run[s] the subagent in a temporary git worktree ... By default, the copy branches from your default branch rather than the parent session's `HEAD`"; removed if no changes. Nested subagents are defined "in the same scopes as a top-level one" (no documented depth restriction on `isolation`). — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Max run length: no documented wall-clock cap. Only `maxTurns`: "When the subagent reaches the limit, Claude Code returns its output marked as partial, and Claude can resume it" (partial marking v2.1.246+). — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Concurrency: "By default, at least 20 subagents can run at once in a session"; beyond that `Concurrent subagent limit reached`. `CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION` (old cap 200) "Removed in v2.1.224 and now a no-op". — [sub-agents](https://code.claude.com/docs/en/sub-agents); [env-vars](https://code.claude.com/docs/en/env-vars)
- Compaction: "Subagents support automatic compaction" at the auto-compact window; per-subagent `autoCompactWindow` frontmatter (>=100000, v2.1.296+). Main-conversation compaction leaves subagent transcripts unaffected. — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Resume: "Claude uses the `SendMessage` tool with the agent's ID or name as the `to` field to resume it. `SendMessage` doesn't require agent teams"; resumed subagents "retain their full conversation history"; a completed subagent messaged via SendMessage "can resume in the background without a new `Agent` invocation". Transcripts persist per session at `~/.claude/projects/{project}/{sessionId}/subagents/agent-{agentId}.jsonl`, deleted after `cleanupPeriodDays` (30 days default). Names survive restart only if given since the last compaction (v2.1.299+); otherwise use the agent ID. A subagent you stopped with `x` in `/tasks` "doesn't auto-resume". — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Results: "A background subagent's results reach Claude as a completion notification in a later turn." Mid-task messages from the launcher are treated "as normal task direction"; "A message from an agent doesn't count as your approval for a pending permission prompt." — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Docs' own guidance: use the main conversation when "The task needs frequent back-and-forth or iterative refinement" or "Multiple phases share significant context". — [sub-agents](https://code.claude.com/docs/en/sub-agents)

### Inferences
- A PO subagent cannot ask the user anything mid-run (no `AskUserQuestion`); questions must go via tracker comments, `SendMessage` to `main` (kept by background subagents; the sibling roster lists `main`), or by ending its run with a question for the CTO to relay and then resuming it.
- Depth budget fits exactly: CTO(0) -> PO(1) -> developer/reviewer/qa/researcher(2) -> one more layer(3). Any existing nested use inside developer/reviewer (e.g. a verifier per finding) consumes the last layer.
- Because the plugin PO cannot set `permissionMode`, and all its prompts (merges, pushes, tracker transitions) surface in the CTO session, the "executive" session becomes the permission inbox.
- Tracker+git-as-state still works (MCP + Bash kept), which also mitigates the restart problem: a fresh PO subagent can re-derive state from tracker+git.

### Gaps
- Not documented whether `isolation: worktree` is honored for a depth-2 subagent spawned by a background subagent; assumed yes, unverified.
- No documented maximum wall-clock duration for a single subagent run; practical limits (API errors, stalls) are not specified for non-workflow subagents.

## Q2. Agent teams: CTO main session as lead, PO as a teammate

### Takeaway
Experimental (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`). A teammate can spawn subagents but not teammates, and an in-process teammate's subagents are forced to the foreground (so a PO teammate cannot run its 3 developers concurrently in background mode). `/resume` does not restore in-process teammates. Teammates aren't worktree-isolated. Highest token cost.

### Cited Findings
- "Agent teams are experimental and disabled by default. Enable them by setting `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`". Requires an interactive session: in `-p` / Agent SDK "Claude doesn't spawn teammates". — [agent-teams](https://code.claude.com/docs/en/agent-teams)
- Limitations (verbatim headings): "No session resumption with in-process teammates: `/resume` and `/rewind` do not restore in-process teammates"; "Task status can lag"; "One team per session"; "No nested teams: teammates cannot spawn their own teammates. Only the lead can manage the team."; "No background subagents from in-process teammates: an in-process teammate's own subagents run in the foreground, because a teammate's background work can't outlive the lead's process. Claude Code returns an error when a teammate spawns a subagent whose definition sets `background: true`"; "Lead is fixed"; "No per-teammate permission modes at spawn"; "Split panes require tmux or iTerm2". — [agent-teams](https://code.claude.com/docs/en/agent-teams)
- Teammates from subagent definitions: the definition's `tools` list limits the teammate; in-process teammates additionally get `SendMessage` and `TaskCreate/TaskGet/TaskList/TaskUpdate`. — [agent-teams](https://code.claude.com/docs/en/agent-teams)
- Communication: automatic message delivery; "when a teammate finishes and stops, it automatically notifies the lead and includes its final answer"; shared task list; message by name. Lead history does not carry over to teammates. — [agent-teams](https://code.claude.com/docs/en/agent-teams)
- Permissions: "A new teammate starts with the lead's mode, including `bypassPermissions`"; "Teammate permission prompts appear in the lead session, so approve them there yourself." — [agent-teams](https://code.claude.com/docs/en/agent-teams)
- Side effect: with teams enabled, "a subagent that Claude names launches as a teammate, so teams can form even when you didn't ask for one", unless the call is a fork or passes `isolation` on the call itself (frontmatter `isolation` doesn't prevent it, "and the teammate then runs in the main session's working directory"). — [agent-teams](https://code.claude.com/docs/en/agent-teams); [sub-agents](https://code.claude.com/docs/en/sub-agents)
- "Agent teams don't isolate teammates in worktrees, so partition the work". — [agents](https://code.claude.com/docs/en/agents)
- Cost: "Agent teams use approximately 7x more tokens than standard sessions when teammates run in plan mode". Teammate prompt cache holds 5 minutes by default (set `subagentPromptCacheTtl` to `1h`). — [costs](https://code.claude.com/docs/en/costs); [agent-teams](https://code.claude.com/docs/en/agent-teams)

### Inferences
- A PO teammate could still call the Agent tool for developer/reviewer/qa, but each call blocks the PO (foreground); parallel up-to-3 tasks would require several Agent calls in one turn (whether they run concurrently in the foreground is unverified).
- After a CTO-session restart, the PO teammate is gone; tracker+git-as-state means a newly spawned PO can recover, but its conversation context is lost.

### Gaps
- Docs do not state whether teammates have `AskUserQuestion`; teammates appear to route questions to the lead via messages (unverified).

## Q3. PO as its own session: background sessions / agent view / `--agent`, monitored and messaged by the CTO session

### Takeaway
The most complete fit today. `claude --agent product-team:po --bg "continue production"` (or `claude agents --agent product-team:po`) starts the PO as a full main-thread session under a supervisor process: it keeps `AskUserQuestion` (shown as "Needs input" in agent view), the full Agent tool with depth 3 and worktree isolation, Workflow, compaction, and survives terminal close and sleep. The CTO main session (its own `agent` setting) can find it with `ListAgents` and message it with `SendMessage`, and can subscribe with `notify_when_idle`. Caveats: research preview; local only (stops on shutdown); background sessions auto-move into a worktree before editing (setting `worktree.bgIsolation`); permission prompts must be answered by attaching to the PO session; messages between sessions can't grant permissions and are held by default if the receiver runs in bypassPermissions.

### Cited Findings
- `--bg`, `--background`: "Start the session as a background agent and return immediately. Prints the session ID and management commands. ... or with `--agent` to run a specific subagent." Example: `claude --agent code-reviewer --bg "address review comments on PR 1234"`. When it resumes/restarts, "Claude Code restores the agent and its tool restrictions". — [cli-reference](https://code.claude.com/docs/en/cli-reference); [agent-view](https://code.claude.com/docs/en/agent-view)
- Management commands: `claude agents` (agent view; `--json`, `--cwd`; dispatch defaults `--permission-mode`, `--model`, `--effort`, `--agent`), `claude attach <id|name>`, `claude logs <id|name>`, `claude respawn <id>`, `claude stop <id>`. — [cli-reference](https://code.claude.com/docs/en/cli-reference)
- `agent` setting: "Run the main thread as a named subagent ... The same key sets the default agent for sessions you dispatch from `claude agents`." `claude agents --agent` "defaults to the `agent` setting if one is set, otherwise the built-in catch-all `claude` agent". — [settings-reference](https://code.claude.com/docs/en/settings-reference); [agent-view](https://code.claude.com/docs/en/agent-view)
- "Agent view is in research preview." Each background session "is a full Claude Code conversation that keeps running without a terminal attached". — [agent-view](https://code.claude.com/docs/en/agent-view)
- Questions: state "Needs input" = "waiting on something only you can provide: an answer to a question, a permission decision ..."; peek panel lets you answer a question with predefined choices by number; but for "A permission prompt or another dialog ... replying doesn't answer it. To answer the dialog, attach". — [agent-view](https://code.claude.com/docs/en/agent-view)
- Supervisor: sessions keep running after closing agent view/shell; "Sessions are also preserved when your machine sleeps"; idle >~1h unattached -> process stopped, conversation stays on disk and resumes on reply (`Ctrl+T` pin keeps it running); "A running subagent, workflow, or monitor counts as working". Background subagents carry over across process restarts; "A dynamic workflow continues only when Claude relaunches it". Limitations: "Rate limits apply ... ten agents in parallel uses quota roughly ten times as fast"; "Sessions are local ... stop if the machine shuts down"; "Claude-created worktrees are deleted with the session". — [agent-view](https://code.claude.com/docs/en/agent-view)
- File isolation: "Before editing files, Claude moves the session into an isolated git worktree under `.claude/worktrees/`"; skipped e.g. when backgrounded with `←`/`/background` or already in a linked worktree; disable with `"worktree": {"bgIsolation": "none"}` in project `.claude/settings.json`. — [agent-view](https://code.claude.com/docs/en/agent-view)
- Permission mode for `claude --bg` / `claude agents` from a shell: "the new session starts the way a new `claude` session in that directory would"; bypassPermissions in background requires accepting the bypass disclaimer. Mode/model/effort persist across supervisor restarts. — [agent-view](https://code.claude.com/docs/en/agent-view)
- Cross-session messaging: "Claude discovers the target with `ListAgents` and sends with `SendMessage`"; requires v2.1.224+ (macOS/Linux), v2.1.234+ native Windows; on by default. `/list-agents` (alias `/peers`) lists subagents, teammates, "Your other local sessions ... including background sessions", and cloud/Remote Control sessions when connected to Remote Control. — [cross-session-messaging](https://code.claude.com/docs/en/cross-session-messaging); CHANGELOG v2.1.224
- Delivery: "The receiving Claude reads the message between tool calls during an active turn. When the receiving session is idle, Claude Code starts a new turn with the message." Delivered messages count toward usage "like a prompt you type". — [cross-session-messaging](https://code.claude.com/docs/en/cross-session-messaging)
- `notify_when_idle` (v2.1.236+): one notice when the other session next goes idle or exits; dropped after 12 hours; "Only the Claude in your main conversation can subscribe, and only to your sessions on this machine." — [cross-session-messaging](https://code.claude.com/docs/en/cross-session-messaging)
- Authority: a cross-session message "can't approve anything", slash commands in it don't run, and receiving session's permission prompts still fire. CHANGELOG v2.1.166: relayed messages "no longer carry user authority". — [cross-session-messaging](https://code.claude.com/docs/en/cross-session-messaging); [CHANGELOG](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
- `crossSessionInbound` (`accept`/`hold`/`refuse`); default: if the receiver bypasses permission prompts, "Claude Code holds each message for your approval" unless the sender also bypasses; held dialog in an unattached background session stays open. Max 100 held. — [cross-session-messaging](https://code.claude.com/docs/en/cross-session-messaging)
- Limits: plain text only; ~1M character cap per same-machine message; bursts refused; "queues at most 50 accepted messages"; slow ping-pong loops "can exchange thousands of messages without a prompt from you". — [cross-session-messaging](https://code.claude.com/docs/en/cross-session-messaging)
- Agent view comparison: "agent view sessions report results only to you" (no automatic report-back), whereas subagents report to the spawner. — [agents](https://code.claude.com/docs/en/agents)

### Inferences
- Suggested wiring: project `.claude/settings.json` `"agent"` = a CTO/executive agent; PO started via `claude --agent product-team:po --bg` (the CTO session could run that via Bash, though that is not a documented tool flow). The CTO session asks status via `SendMessage` or reads the tracker directly; "continue production" becomes a message to the PO session.
- Worktree auto-move matters for a PO that merges and pushes to main: either set `worktree.bgIsolation: "none"` or ensure merges/pushes happen from the main checkout (this repo's auto-mode rule forbids `git push origin main` from a worktree).
- Context exhaustion: PO is a main thread, so normal session auto-compaction applies; tracker+git remain the source of truth so a `claude respawn`/fresh PO dispatch is cheap to recover.
- Cost: two always-on sessions (CTO + PO) plus PO's subagents; each cross-session message is a billed turn in the receiver.

### Gaps
- Not documented whether `--bg` with a plugin-scoped agent name (`product-team:po`) resolves the same as project agents (the doc says it "searches the session's own directory for the agent first"; plugin case unverified).
- No docs on a CTO session programmatically starting a background session other than via shell.

## Q4. Separate terminal `--agent`, Remote Control, cloud sessions, Projects, scheduled tasks

### Takeaway
A PO in a separate interactive terminal (`claude --agent product-team:po`, optionally `--remote-control`) behaves like option C but dies with the terminal. Projects (public beta, claude.ai/code + desktop + mobile, not CLI) is Anthropic's built-in "executive conversation + coordinator + parallel threads" model, but the coordinator is Anthropic's "Project coordinator", not a custom PO agent, and cloud threads don't apply `.claude/settings.json` permissions/hooks/env or `.mcp.json`. Scheduled tasks can periodically "continue production" but cannot hold a conversation.

### Cited Findings
- Remote Control: local session reachable from claude.ai/code or mobile; "your computer has to stay on and the `claude` process has to keep running"; outside server mode "each Claude Code instance supports one remote session at a time"; `claude remote-control` server mode with `--spawn same-dir|worktree|session` and `--capacity <N>` (default 32). — [remote-control](https://code.claude.com/docs/en/remote-control)
- Projects: "A project is one ongoing conversation where Claude coordinates a stream of related work for you. You tell it what needs doing and it starts a thread for each task." "The project conversation: one long-running session where Claude acts as the Project coordinator ... It sees what threads report back, not every step they take." Public beta on Pro, Max, Ultra, Team, Enterprise; "They aren't available in the terminal CLI, the VS Code extension, or the JetBrains plugin." — [claude-projects](https://code.claude.com/docs/en/claude-projects)
- Project threads: cloud sessions (or local via Remote Control, v2.1.302+, `claude remote-control --spawn worktree`); load repo `CLAUDE.md`, skills, agents, commands, but not `.mcp.json`, `.claude/settings.json` hooks, permission rules, or `env`; plugins only if enabled at claude.ai/customize/plugins; GitHub (github.com) only for code. Thread approvals: "the prompt is inside that thread and the thread waits until you answer it there". Limits on thread count given in chat are "not a hard cap". Sandbox may resume "from a fresh clone, so uncommitted changes can be lost". — [claude-projects](https://code.claude.com/docs/en/claude-projects)
- Projects cost: "You reach your usage limits sooner with a project than with a single session"; conversation, running threads and PR-watching threads all draw usage. — [claude-projects](https://code.claude.com/docs/en/claude-projects)
- Cloud scheduled tasks (formerly routines): research preview; run "as full Claude Code cloud sessions" on schedule/API/GitHub triggers; minimum interval 1 hour; start in auto mode; 100 scheduled runs/hour per account. `/loop`: session-scoped, min interval 1 minute, recurring tasks expire after 30 days (7 before v2.1.330). Desktop scheduled tasks run locally. — [routines](https://code.claude.com/docs/en/routines); [scheduled-tasks](https://code.claude.com/docs/en/scheduled-tasks)

### Inferences
- Projects matches the "executive conversation" pattern but replaces the custom PO with Anthropic's coordinator; the PO's procedure would have to live in project instructions/repo `CLAUDE.md`/agents, and the tracker would need a claude.ai connector (no `.mcp.json`). GitHub-only constraint may exclude Bitbucket-hosted repos.
- A `/loop` inside the PO background session (e.g. hourly "continue production") keeps the session "working" under the supervisor.

### Gaps
- Not documented whether a cloud scheduled task or project thread can start as a named custom/plugin agent (equivalent of `--agent`).

## Q5. Dynamic workflows (Workflow tool) as the orchestrator

### Takeaway
A workflow script can fan out developer/reviewer/qa agents with `agentType` and `isolation: 'worktree'`, but cannot ask the user anything mid-run, has no direct I/O, and does not continue on its own if the session is backgrounded/exited. It fits one bounded batch ("implement these 3 ready tickets, review, QA"), not a long-lived PO.

### Cited Findings
- "No mid-run user input: A run pauses on its own only for agent permission prompts and a usage-limit wait. For sign-off between stages, run each stage as its own workflow"; "No direct filesystem or shell access from the workflow itself"; no `import()`; up to 16 concurrent agents by default (`CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`, 1-256, v2.1.269+); 1,000 `agent()` calls per run; 4,096 items per `parallel()`/`pipeline()`. — [workflows](https://code.claude.com/docs/en/workflows)
- Conflict: the bundled workflow-authoring reference (Claude Code's own skill text, not a web page) says local `agent()` calls "are capped at 6 at a time per workflow"; the workflows doc says 16 by default. Unresolved.
- `agent()` options (workflow-authoring skill): `label, phase, schema, model, effort, isolation: 'worktree', agentType` (custom subagent type from the same registry as the Agent tool); workflow agents reach session MCP tools via ToolSearch; `Date.now()`/`Math.random()` throw.
- "If you background your session or exit Claude Code while a workflow run is in progress, the run doesn't continue on its own"; resumable within the same session from saved results. Workflow runs pause at usage limits only in interactive terminal sessions, not in background sessions or Remote Control. — [workflows](https://code.claude.com/docs/en/workflows)
- `Workflow` is removed from every subagent's tools, so a subagent PO can't launch one; a main-thread PO (option C) can. — [sub-agents](https://code.claude.com/docs/en/sub-agents)
- Cost: `Large workflow` warning above 25 agents or 1.5M projected tokens (advisory). — [workflows](https://code.claude.com/docs/en/workflows)

### Inferences
- Workflows are a tool the PO could use for a batch, not a replacement for the PO; tracker transitions and merges would have to be done by agents inside the script or by the PO afterwards.

### Gaps
- Not documented whether workflow agents themselves can spawn nested subagents via the Agent tool.

## Q6. Cross-option summary (questions, context exhaustion, cost, tracker+git state)

### Takeaway
Only option C (PO as its own background session) and option D (separate terminal) keep the PO a full main thread with `AskUserQuestion`, unrestricted subagent dispatch, Workflow, and its own compaction, while letting a CTO session talk to it via `SendMessage`. Options A and B make the PO a dependent of the CTO session (tool loss, prompts surfacing in CTO, lost on resume for B). E and G change who orchestrates.

### Cited Findings
- Question routing: subagent -> no `AskUserQuestion` ([sub-agents](https://code.claude.com/docs/en/sub-agents)); teammate -> messages lead, prompts in lead ([agent-teams](https://code.claude.com/docs/en/agent-teams)); background session -> "Needs input" in agent view, answer via peek or attach ([agent-view](https://code.claude.com/docs/en/agent-view)); project thread -> answer inside the thread ([claude-projects](https://code.claude.com/docs/en/claude-projects)); workflow -> none ([workflows](https://code.claude.com/docs/en/workflows)).
- Context exhaustion: subagents auto-compact ([sub-agents](https://code.claude.com/docs/en/sub-agents)); project threads compact automatically and the conversation "works from recent messages, recent threads, and project memory" ([claude-projects](https://code.claude.com/docs/en/claude-projects)); workflow intermediate results live in script variables, not context ([workflows](https://code.claude.com/docs/en/workflows)).
- Cost ordering per docs: subagents "Lower: results summarized back to main context"; agent teams "Higher: each teammate is a separate Claude instance" (~7x in plan mode); background sessions consume quota per session; projects use limits faster than a single session. — [agent-teams](https://code.claude.com/docs/en/agent-teams); [costs](https://code.claude.com/docs/en/costs); [agent-view](https://code.claude.com/docs/en/agent-view); [claude-projects](https://code.claude.com/docs/en/claude-projects)

### Inferences
- Tracker+git-as-state survives every option and is the main mitigation for each option's persistence weakness (teammate loss on `/resume`, subagent name loss after compaction, background session stop on shutdown, cloud sandbox fresh clone).
- In all local options, permission prompts end up wherever the PO's process is "attached" (CTO session for A/B, the PO session itself for C/D), and cross-session messages can never approve them; an executive-only main session therefore only stays quiet if the PO runs in a mode/allowlist that pre-approves its routine actions.

### Gaps
- No official numeric cost comparison between a PO-as-subagent and a PO-as-background-session.
