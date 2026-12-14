# What the human talks to in multi-agent "AI software team" frameworks and products

Research date: 2026-12-14. Pages were fetched on that date unless noted. Anything marked **[unverified]** came from background knowledge or search snippets, not a fetched primary source.

## Claude Code ecosystem: who is the user's main session?

### Takeaway
Most Claude Code plugins have the user talk directly to one orchestrator, either the main session or a front-desk agent, which then dispatches specialist subagents. None of the sources I fetched has a separate "CEO/CTO" agent sitting above a PM/PO orchestrator. BMAD v7 is the closest case. Its `bmad` "Chief of Staff" sits above the PM/PO personas, but it acts as a router and help desk: it tells the user which persona or skill to run next and often sends them to a fresh chat. It is not a manager that relays messages down to them.

### Cited Findings
- **BMAD-METHOD v7:** "the BMad Agent (`bmad`) is your Chief of Staff inside your coding tool." The docs say it "coordinates everything, answers every question, and grows with every module you add." The specialist personas are John (PM, `bmad-agent-pm`), Sofia (PO, `bmad-agent-po`), Mary (Analyst), Sally (UX), Winston (Architect) and Amelia (Dev), described as "the specialist personas you can talk to at each stage." — [BMad docs home](https://docs.bmad-method.org/)
- **BMAD Chief of Staff behaviour:** you state a goal in plain language and it works out the next step. For a single clear next step it "tells you whether to start a fresh chat or runs it for you on request." For a short multi-skill task it runs the skills one at a time and checks each result with you. It tracks the "active initiative" so the specialist agents save documents and tickets in the right folder. The page does **not** say that it launches John, Sofia or the other personas as subagents. — [The BMad Agent](https://docs.bmad-method.org/start/the-bmad-agent/)
- **BMAD routing:** routing depends on the starting point. A feature that needs team agreement goes to John's PRD work, and a single clear change goes straight to `bmad-build`. — [BMad docs home](https://docs.bmad-method.org/)
- **BMAD versions:** Game Dev Studio is listed as "v6.12 — v7 coming soon." The Chief of Staff framing is therefore new in v7. Earlier versions had a `bmad-master`/orchestrator persona **[unverified: from background knowledge; the v7 page does not use the term "bmad-master"]**. — [BMad docs home](https://docs.bmad-method.org/)
- **Anthropic claude-security plugin (v0.13.1, read locally):** the orchestrator is "for use only as the main agent of a session (`claude --agent claude-security:claude-security`)" and is told never to be dispatched as a subagent. Its prompt begins "You are the Security Lead." It must "Work end to end without waiting on the user." It may ask a question "only when it lands at the very start of the job while the user is demonstrably still present." It holds the plan in the task list and dispatches researcher, verifier and patch subagents itself. The user therefore talks to the lead (orchestrator) directly, with no layer above it. — local file `~/.claude/plugins/cache/claude-plugins-official/claude-security/0.13.1/agents/claude-security.md` (no public URL fetched)
- **claude-flow / ruflo:** a "queen" coordinator directs worker agents in a hive-mind. The queen agent file has it write status reports to shared memory at a fixed interval. In the sources found, the human interacts through CLI commands (`hive-mind init`, `spawn --role queen`, `sessions --active`) and an interactive wizard. No source describes a separate chat or dashboard for talking to the queen. — [queen-coordinator.md (claude-flow 3.10.10, unpkg)](https://unpkg.com/claude-flow@3.10.10/.claude/agents/hive-mind/queen-coordinator.md); [hive-mind SKILL.md](https://raw.githubusercontent.com/ruvnet/claude-flow/HEAD/.agents/skills/hive-mind/SKILL.md). These are search-result summaries; I did not read the files in full.
- **obra/superpowers:** the user's main session is the orchestrator. Skills such as `subagent-driven-development` and `dispatching-parallel-agents` have the main session dispatch subagents per task, and there is no persona hierarchy. **[unverified: from the skill descriptions installed in this environment, not a fetched README]**
- **wshobson/agents and SuperClaude:** both are mainly libraries of specialist subagents or personas and commands that the main session invokes. I found no manager-above-PM layer in either. **[unverified: not fetched in this session]**
- **Anthropic's own guidance on Claude Code subagents:** Cognition (a competitor) points to Claude Code as a restrained design. Its subagents answer narrow questions and "don't write code or run in parallel with the main agent," which keeps the main agent's context consistent. — [Cognition, "Don't Build Multi-Agents" (2025-06-12)](https://cognition.com/blog/dont-build-multi-agents)

### Inferences
- In this ecosystem the dominant pattern is **one human-facing orchestrator = main session**, as in claude-security's Security Lead, the superpowers main session and claude-flow's queen. That matches the plugin's current "PO as main agent" design.
- BMAD v7's Chief of Staff is the only real "layer above the PM/PO." It is a **navigator/concierge** that hands the user off to specialist personas, often in fresh chats. It does not proxy the user's messages through a chain of managers. If the plugin adds a CEO-facing layer, BMAD suggests a thin router or status desk rather than a relaying manager.

### Gaps
- I found no Claude Code plugin with an explicit CEO/CTO/manager agent above a PM/PO orchestrator.
- I did not fetch the READMEs for wshobson/agents, SuperClaude or obra/superpowers, so their descriptions above are unverified.
- BMAD docs do not say whether the Chief of Staff spawns personas as subagents or only tells the user to switch. That point is unresolved.

## Research systems: role hierarchies and what papers report about extra layers

### Takeaway
Research systems such as ChatDev and MetaGPT take a single one-line requirement from the human and then run a fixed internal role hierarchy (CEO/CTO or PM/architect). The human is a client at the top, not a participant in each layer. Studies of failures point to inter-agent misalignment, missing clarification and weak verification. The reported fixes were sharper role specs, giving the top role the final say, and adding a high-level verification step, not adding management layers. Evidence on hierarchy itself is mixed: a single-leader hierarchy contains faulty agents better than a flat peer mesh.

### Cited Findings
- **ChatDev (arXiv 2307.07924, first submitted 2023-07-16, ACL 2024):** specialised agents work through design, coding and testing phases, guided by a "chat chain" (what to communicate) and "communicative dehallucination" (how to communicate). — [arXiv abstract](https://arxiv.org/abs/2307.07924)
- **ChatDev 1.x human interface:** a one-line `--task`. An optional Human-Agent-Interaction mode (added 2023-09-20, `--config "Human"`) lets the human join "as a reviewer, making suggestions to the programmer." ChatDev 2.0 ("DevAll", released 2026-01-07) is a "Zero-Code Multi-Agent Platform" with a web console where you "Enter your request" and can "provide human-in-the-loop feedback." — [ChatDev README](https://raw.githubusercontent.com/OpenBMB/ChatDev/main/README.md)
- **MetaGPT:** it "takes a one line requirement as input" (`metagpt "Create a 2048 game"`). Its roles are "product managers / architects / project managers / engineers," and its philosophy is "Code = SOP(Team)." MGX (MetaGPT X), launched 2025-02-19, is billed as "the world's first AI agent development team." — [MetaGPT README](https://raw.githubusercontent.com/FoundationAgents/MetaGPT/main/README.md). In MGX the user chats with a team-leader agent ("Mike") **[unverified: not in the README; from background knowledge]**.
- **MAST, "Why Do Multi-Agent LLM Systems Fail?" (Cemri et al., arXiv 2503.13657, v1 2025-03-17, v3 2025-10-26):** the study covers 1,600+ annotated traces from 7 frameworks (MetaGPT, ChatDev, HyperAgent, AppWorld, AG2, Magentic-One, OpenManus). Failure rates ranged from 41% to 86.7%. It identifies 14 failure modes in 3 categories. — [abstract](https://arxiv.org/abs/2503.13657); [HTML v3](https://arxiv.org/html/2503.13657v3)
  - System design: disobey task spec 11.8%, disobey role spec 1.5%, step repetition 15.7%, loss of conversation history 2.8%, unaware of termination 12.4%.
  - Inter-agent misalignment: conversation reset 2.2%, **fail to ask for clarification 6.8%**, task derailment 7.4%, **information withholding 0.85%**, ignored other agent's input 1.9%, reasoning-action mismatch 13.2%.
  - Verification: premature termination 6.2%, no or incomplete verification 8.2%, incorrect verification 9.1%.
  - ChatDev is classed as a "Hierarchical Workflow" with roles CEO, CTO, Programmer, Reviewer and Tester. HyperAgent is hierarchical with a central Planner. AppWorld is a star with a supervisor, and the paper links its premature terminations to that topology plus the lack of a predefined workflow.
  - Example of information withholding: a Phone Agent fails to pass API username requirements up to the Supervisor, and the Supervisor fails to ask for clarification. This is the "lost message between layers" pattern.
  - "Solutions focused on context or communication protocols are often insufficient for FC2 failures." The authors attribute these failures to a collapse of agents' "theory of mind."
  - Interventions on ChatDev: better role specs gave +9.4% success. Making the CEO have the final say, so the CTO cannot end the conversation without CEO consensus, also gave +9.4%. A high-level verification step gave +15.6%. Task completion still stayed low.
- **Resilience to faulty agents (Huang et al., arXiv 2408.00989):** the hierarchical structure A→(B↔C) had the smallest performance drop under faulty agents, 5.5% (v4) or 9.2% (v3), against about 26–31% for the other structures. Faults at the planner level hurt the most. A challenge mechanism and a reviewer agent recovered up to 96.4% of errors. — [arXiv 2408.00989](https://arxiv.org/abs/2408.00989v4) (figures from a search summary; I did not read the full paper)
- **Topology and error spread (arXiv 2505.23352):** denser communication topologies spread errors more, and sparser ones resist. — [arXiv 2505.23352](https://arxiv.org/pdf/2505.23352) (search summary)
- **AgentAsk (arXiv 2510.07593):** agent handoffs are the key point where errors propagate. It proposes a lightweight clarifier that asks targeted questions at each handoff. — [arXiv 2510.07593](https://arxiv.org/pdf/2510.07593) (search summary)
- **Cognition, "Don't Build Multi-Agents" (Walden Yan, 2025-06-12):** "Share context, and share full agent traces, not just individual messages." The article also says "conflicting decisions carry bad results" and that "in 2025, running multiple agents in collaboration only results in fragile systems." It recommends a single-threaded linear agent plus history compression for long tasks. Its Flappy Bird example shows nuance lost at handoffs, the "telephone game." — [Cognition blog](https://cognition.com/blog/dont-build-multi-agents)
- **Anthropic, multi-agent research system (engineering blog, 2025-06):**
  - The lead agent is the only component that interacts with the user.
  - The lead saves its plan to memory because "if the context window exceeds 200,000 tokens it will be truncated."
  - Subagents write large outputs to external storage and pass back references to avoid a "game of telephone."
  - Multi-agent setups use about "15× more tokens than chats."
  - Running subagents synchronously creates bottlenecks: the lead cannot steer mid-task.
  - [Anthropic engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- AgentVerse, MASAI and HyperAgent: I did not fetch their papers. HyperAgent appears in MAST as a hierarchical Planner-led system (see above). AgentVerse and MASAI are **[gap]**.

### Inferences
- Each added layer is one more handoff. Information withholding, failure to ask for clarification and task derailment happen at handoffs. A CEO-agent → PO-agent → dev chain adds a handoff between the human and the planner, which is exactly where nuance is lost (Cognition, MAST, AgentAsk).
- The evidence favours **one authoritative top role with the final say** (MAST's CEO-final-say fix) and **contained hierarchy** (Huang et al.). In the plugin, the human already fills the "CEO with final say" role. Adding an LLM CEO would put a model in the seat that the MAST intervention gave to the top authority.
- Verification beat structure in the MAST interventions (+15.6% vs +9.4%). Investing in reviewer/QA gates is better supported than adding management layers.
- Anthropic's lessons on context bloat (memory files, references instead of copies) apply directly to a PO main session that also chats with the human.

### Gaps
- I found no controlled study comparing "human talks to PM" with "human talks to an executive agent above the PM" in a software-team setting.
- The Huang et al. and topology results come from search-result summaries, and the exact setups were not verified.
- AgentVerse and MASAI were not covered.

## Products: is the human's interface an orchestrator chat, a ticket board, or both?

### Takeaway
Commercial coding agents converge on **both**. Work starts from tickets or mentions in Linear, Jira, GitHub issues or Slack, and progress, questions and results flow back into the ticket or thread. A chat or session view exists for steering. Humans stay the owners of the ticket. None of the products I checked put an executive agent between the human and the agent doing the work.

### Cited Findings
- **Devin + Linear:** a session starts when you assign a ticket to Devin (default playbook), mention @Devin in a comment (the comment text becomes the prompt) or add a playbook label. Devin then "communicates through Linear's agent session interface," with a link back to the Devin web-app session. — [Devin Linear docs](https://docs.devin.ai/integrations/linear) (via search summary)
- **Devin + Slack:** tagging @Devin starts a session. Devin replies in-thread with updates and questions. Inline keywords ("sleep", "archive") control the session, and Devin wakes only when re-tagged. — [Devin Slack docs](https://docs.devin.ai/integrations/slack) (via search summary)
- **Linear agent platform:** agents "behave similar to other users in a workspace" and can be @mentioned or delegated issues. Delegating makes the agent the delegate, not the assignee, "so humans maintain ownership while agents act on their behalf." Sessions are created automatically. "Session state is visible to users." Agents should emit a `thought` within 10 seconds. Agents cannot be project leads. — [Linear developers: agents](https://linear.app/developers/agents)
- **Factory Droids:** you assign Factory to a Linear issue or mention it in a comment, and progress is posted back to the issue. In Slack, an @mention starts a headless session, and one integration table says only the mentioning message is passed as context. Droids open PRs for humans to review. The Linear integration was listed as "Private Preview" in the docs, but another source says delegations went GA, so the sources conflict. — [Factory Linear docs](https://docs.factory.ai/integrations/linear); [Factory changelog 1.8](https://docs.factory.ai/changelog/1-8); [Factory "AI project manager" page](https://factory.ai/product/ai-project-manager) (search summaries)
- **GitHub Copilot coding agent (cloud agent):**
  - Sessions start from "issues, agents tab, dashboard, Copilot Chat, new repositories, and failing GitHub Actions runs."
  - They can also start from IDEs, CLI, REST API, MCP, and Jira, Slack, Teams, Azure Boards and Linear integrations.
  - Copilot "will start working on the task in the background."
  - Automations can trigger sessions on events or schedules.
  - The human steers in the session, reviews PRs and uses "Watch and fix" on merge blockers. "Shared sessions and pull requests let teammates with repository access follow the work."
  - [About coding agent](https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent); [Start a session](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/create-a-pr)
  - The fetched pages do not use the names "Agent HQ" or "mission control" **[unverified whether those names are current]**.
- **Cursor background agents and OpenHands:** I did not fetch these. Cursor background agents start from the editor, web, Slack or Linear and report back in that thread or issue, and OpenHands offers a chat UI plus GitHub/Slack resolvers **[unverified: background knowledge]**.
- **Cognition's own practice:** Cognition runs Devin from Slack/Linear tickets internally ("how cognition uses devin to build devin"). — [Cognition blog](https://cognition.ai/blog/how-cognition-uses-devin-to-build-devin) (title only from search; not read)

### Inferences
- Industry practice is **ticket as system of record plus a session chat for steering**. Questions the agent asks go into the ticket or thread where the human already is. This matches the plugin's "PO posts questions as tracker comments" design.
- Products avoid a manager agent between the human and the worker. The human (or Linear's "humans maintain ownership" rule) is the authority, and agents are delegates.

### Gaps
- Cursor, OpenHands and "Agent HQ" details were not verified from primary sources in this session.
- I found no product data on how often humans miss agent questions posted to tickets.

## Reported failure modes of the human-facing orchestrator arrangement

### Takeaway
The documented risks are:
- the orchestrator's context filling up and truncating;
- nuance lost at each handoff (telephone game);
- agents failing to ask for clarification, or withholding information;
- synchronous bottlenecks and latency;
- token cost that grows with the number of agents.

I found only indirect evidence for "human micromanaging," role drift or lost questions in ticket-based setups.

### Cited Findings
- **Context bloat:** the lead agent saves its plan to memory because context over 200k tokens is truncated. It spawns fresh subagents and recovers the plan from memory. — [Anthropic engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- **Telephone game:** subagent outputs should go to the filesystem or external storage, with only references passed back. — [Anthropic engineering](https://www.anthropic.com/engineering/multi-agent-research-system); also Cognition's handoff argument — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- **Lost or unasked questions:** the MAST rates are fail-to-ask-for-clarification 6.8% and information withholding 0.85%, with a supervisor-chain example. — [MAST HTML](https://arxiv.org/html/2503.13657v3)
- **Role drift:** disobey role specification was 1.5% and task derailment 7.4%. Improving role specs gave +9.4% in ChatDev. — [MAST HTML](https://arxiv.org/html/2503.13657v3)
- **Termination and authority:** letting the CTO end the dialogue without the CEO hurt ChatDev, and giving the CEO the final say improved it. — [MAST HTML](https://arxiv.org/html/2503.13657v3)
- **Latency and cost:** about 15× chat tokens. Synchronous subagent execution blocks steering, and one slow subagent stalls the system. — [Anthropic engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- **Human availability:** claude-security tells its lead to ask questions only at the start "while the user is demonstrably still present," and otherwise to decide and proceed. This is a design response to absent humans and lost questions. — local claude-security agent file (see the first section)
- **Slack context loss:** Factory passes only the mentioning Slack message as context, not earlier thread messages. Instructions left earlier in a thread can be lost. — [Factory Linear docs / integration table](https://docs.factory.ai/integrations/linear) (search summary)

### Inferences
- An extra CEO/CTO-facing agent would add one more context window to keep in sync and one more handoff where questions can be lost. It might reduce context bloat in the PO by moving human chat out of the PO's context. No source measured that trade-off.
- Pros of keeping the PO as the main session:
  - The decision-maker hears the human directly, with no telephone game. This matches claude-security, Anthropic's lead-agent pattern, and the product convention of delegating directly to the worker.
  - It costs fewer tokens and adds less latency.
- Cons of keeping the PO as the main session:
  - Human chat and status requests consume the PO's context, which can be mitigated with memory files and tracker-as-record (Anthropic).
  - The PO must split time between serving the human and running the team.
- Pros of an exec layer:
  - A stable "CEO desk" for status and navigation, as with BMAD's Chief of Staff.
  - The PO's context is shielded.
- Cons of an exec layer:
  - An extra handoff, where MAST's withholding, clarification and derailment failures occur.
  - The exec agent duplicates the authority the human already holds.
  - More cost.
- A middle path seen in practice: the tracker or board is the system of record, and the PO posts questions there (Linear, Devin, Factory, Copilot). A thin status skill or command answers "status report" by reading the board, instead of adding a persistent manager agent.

### Gaps
- I found no sourced report quantifying "human micromanaging the orchestrator" or questions lost in ticket comments.
- I found no A/B evidence on adding an exec layer above a PM agent.
