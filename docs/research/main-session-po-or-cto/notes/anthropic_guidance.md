# Anthropic guidance (2024–2026) on where the human sits relative to an orchestrator agent

Applied question: in a Claude Code "product team" plugin, should the user's main session be the Product Owner (orchestrator) itself, or a CEO/CTO-facing session above a PO?

Source dates as shown on the pages fetched 2026-12-14. Quotes are short and exact as returned by the fetch tool; WebFetch summarizes pages through a small model, so treat long quotes as near-verbatim and check the original before quoting in public.

---

## 1. Multi-agent research system (June 2025): lead agent role, user interaction, lead context management

### Takeaway
Anthropic's flagship multi-agent system has exactly one coordinating layer: the user's query goes straight to the lead agent, which plans, spawns subagents, synthesizes, and returns the answer. There is no layer between user and lead. The lead keeps its plan in external memory because its own context fills up, and Anthropic explicitly says coding is a weaker fit for multi-agent than research.

### Cited Findings
- Published Jun 13, 2025. The lead (LeadResearcher) "analyzes it, develops a strategy, and spawns subagents to explore different aspects simultaneously"; it decides whether more research is needed and can add subagents or refine strategy — [Anthropic, How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- User interaction is direct with the lead: a user submits a query and "The final research results, complete with citations, are then returned to the user." — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- Lead context: the lead saves its plan to Memory because "if the context window exceeds 200,000 tokens it will be truncated and it is important to retain the plan." Agents "summarize completed work phases and store essential information in external memory", and can "spawn fresh subagents with clean contexts while maintaining continuity through careful handoffs." — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- To avoid information loss through the coordinator ("telephone game"), "Subagents call tools to store their work in external systems, then pass lightweight references back to the coordinator." — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- Cost: agents use ~4x the tokens of chat; "Multi-agent systems use about 15× more tokens than chats." Tasks must be valuable enough to justify it. — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- Fit: domains needing shared context or with many inter-agent dependencies "are not a good fit for multi-agent systems today"; "most coding tasks involve fewer truly parallelizable tasks than research." — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- Synchronous bottleneck: "our lead agents execute subagents synchronously" and while waiting "the lead agent can't steer subagents." — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- Delegation failure mode: early versions were "spawning 50 subagents for simple queries"; each subagent needs "an objective, an output format", tool guidance and clear boundaries. — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- Human role is evaluation, not a management tier: "Human evaluation catches what automation misses"; "manual testing remains essential." — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- The post does not discuss hierarchy depth beyond one lead plus subagents. — [same](https://www.anthropic.com/engineering/multi-agent-research-system)

### Inferences
- The canonical Anthropic pattern is human → lead → workers. A CTO layer above the PO would be a second coordinator, which none of the primary posts model.
- The lead keeps its own state outside its context (plan in memory, subagent work in external stores). The plugin's "tracker and git are the only state" matches this; it is what lets the PO survive compaction or a fresh session.

### Gaps
- The post does not say how the lead handles mid-run user chat. Users submit one query and get one result, so there is no evidence there on a long-lived lead that also chats.

---

## 2. "Building effective agents" (Dec 2024): orchestrator-workers, when to add layers

### Takeaway
Use the simplest solution, and add complexity only when it measurably improves outcomes. Orchestrator-workers is described as one central LLM that delegates to workers. Humans come in at checkpoints and blockers; they are not an extra agent layer.

### Cited Findings
- Published Dec 19, 2024: "we recommend finding the simplest solution possible, and only increasing complexity when needed"; add complexity "only when it demonstrably improves outcomes"; "add multi-step agentic systems only when simpler solutions fall short." — [Anthropic, Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- Orchestrator-workers: "a central LLM dynamically breaks down tasks, delegates them to worker LLMs, and synthesizes their results"; suited to "complex tasks where you can't predict the subtasks needed." — [same](https://www.anthropic.com/engineering/building-effective-agents)
- Human role: "Agents can then pause for human feedback at checkpoints or when encountering blockers"; use stopping conditions "(such as a maximum number of iterations) to maintain control." — [same](https://www.anthropic.com/engineering/building-effective-agents)
- Extra abstraction layers "can obscure the underlying prompts"; "Incorrect assumptions about what's under the hood are a common source of customer error." Prioritize transparency by "explicitly showing the agent's planning steps." — [same](https://www.anthropic.com/engineering/building-effective-agents)

### Inferences
- A CTO session that only relays between the human and the PO adds a layer that hides the PO's planning, which runs against the transparency advice. Showing the PO's plan and the board to the human directly meets it.

### Gaps
- No quantitative evidence in this post on the cost of hierarchy depth.

---

## 3. claude.dev / claude.com posts (2026)

### Takeaway
Anthropic's 2026 posts drop fixed org-chart sub-agent roles and mandatory delegation, and give measured cost increases for both. They keep one lead with helpers, with the human setting goals, approving irreversible steps, and taking escalations. In the 1,000-agent run the human was not inside the coordination loop at all; the human sat outside, behind monitors and restarts. The expensive model's context should be kept for decisions.

### Cited Findings

**Unhobbling agent harnesses (Lance Martin, Dec 08, 2026)**
- "Across several enterprise deployments, we found that a single agent using skills to manage its context often outperformed a pre-defined team of specialist sub-agents." — [claude.dev](https://claude.dev/blog/unhobbling-agent-harnesses/)
- "Avoid fixed sub-agent roles (e.g., roles that mirror your org chart)." "Avoid mandatory delegation." "Tell Claude when sub-agent delegation is worthwhile." "Let Claude divide work by the context each part needs." — [same](https://claude.dev/blog/unhobbling-agent-harnesses/)
- Evidence: requiring Claude to send fact-finding to a specialist "raised cost per ticket by ~55%" (1.63¢ → 2.52¢), because "The specialist ran its own lookups, and Claude often looked up the same order anyway." — [same](https://claude.dev/blog/unhobbling-agent-harnesses/)
- Evidence: "a reviewer that checks every tool call raised cost per ticket by ~89% and didn't improve accuracy" (1.81¢ → 3.42¢). Other measured effects: verification ritual ~23%, "be extra careful" booster ~11%. — [same](https://claude.dev/blog/unhobbling-agent-harnesses/)
- Approvals stay: "If Claude stops early, name the kinds of stops to avoid, but keep required approvals." "keep hard limits as backstops." It recommends giving unattended agents a tool to report problems with their task or environment. Listed anti-patterns include "No sense of time". — [same](https://claude.dev/blog/unhobbling-agent-harnesses/)
- Caveat: the support-desk numbers come from anti-patterns the authors planted themselves and are called "illustrative." — [same](https://claude.dev/blog/unhobbling-agent-harnesses/)

**Safely scaling multi-agent teams with Claude Fable 5.2 (Zhang, Peng, Najt, Scholl, Martin; Nov 09, 2026)**
- "The only structure we gave the team was a hierarchy, consisting of one lead and 999 helpers." The lead made one helper per crew a "captain". Helpers were told to "check with the lead if a task was unclear." — [claude.dev](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)
- Coordination went through a shared Postgres database and Git, not messaging: "Agents had no dedicated messaging tools and coordinated only through the database and Git." Each agent could push "only to its own Git branch and open a merge request into main." — [same](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)
- Time awareness: "the harness sent the lead 19 automatic reminders of how much time remained, each encouraging the lead to keep going." — [same](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)
- Human oversight sits outside the team. If the real-time classifier blocks a call, "the whole agent team stops and a person must review the block before the team can restart." Only a block on the lead ends the run; a helper block removes that helper. Offline monitoring "tells the run owners of serious findings." "no single layer of defense is sufficient to contain a team of agents." — [same](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)
- Human direction: "Human direction can also still be useful at certain points. Agents tend to give up on hard problems and misjudge their difficulty." "Human encouragement at such moments can keep agents from stopping too early." Humans restarted the run near hour 18 "from its last save". — [same](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)
- The post does not describe how the lead's context was managed, except that plans and orders were written to database tables. The team "finished faster and used one-third of the output tokens" compared with the earlier run (per the Unhobbling post's summary of it). — [same](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/); [Unhobbling](https://claude.dev/blog/unhobbling-agent-harnesses/)

**Which Claude model should you build with? (Addy Osmani, Nov 09, 2026)**
- "Keep the expensive model's context for the decisions, and let cheaper subagents do the verbose reading." "A lean main context matters more the bigger the main model is." — [claude.dev](https://claude.dev/blog/which-claude-model-should-you-build-with/)
- "A top-tier model leads, splits the task, hands the pieces to many cheaper workers in parallel, and merges what comes back." An Opus 5.5 lead over Sonnet 5.5 workers "cost about a third less than Opus 5.5 alone ... It scored about the same." — [same](https://claude.dev/blog/which-claude-model-should-you-build-with/)
- Limit: "Skip it for one chain of dependent steps or for work that fits in one context window. There, the planning and merging cost more than they save." — [same](https://claude.dev/blog/which-claude-model-should-you-build-with/)
- "Keep code edits and judgment calls on the main model." For replies a person waits on, consider lower effort / faster models: "Think through how long a person can wait before you pick your model and effort level." — [same](https://claude.dev/blog/which-claude-model-should-you-build-with/)

**A harness for every task: dynamic workflows in Claude Code (Thariq Shihipar, Sid Bidasaria; Jun 02, 2026)**
- The default harness "needs to both plan and execute in the same context window," which "can break down over long-running, massively parallel, highly structured and/or adversarial tasks." Failure modes: agentic laziness (e.g. "addressing 35 of the 50 items"), self-preferential bias, and goal drift: "Each summarization step is lossy, and details like edge-case requirements or 'don't do X' constraints can get lost." — [claude.dev](https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/)
- The remedy is a scripted orchestrator spawning subagents with "focused, isolated goals". It is one orchestrating level, with no deeper nesting described. — [same](https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/)
- "parallelism and specialization have to earn their coordination cost"; "most traditional coding tasks do not need a panel of 5 reviewers"; workflows "may end up using significantly more tokens." — [same](https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/)
- Human touchpoints: interviewing the user via AskUserQuestion, and triage workflows "escalating to a human user." — [same](https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/)

**How the Claude Code team thinks about verification (Addy Osmani, Nov 16, 2026)**
- "Your job shifts from reading every diff to defining what 'done' looks like and reviewing the evidence, which is what lets you run many Claudes at once." — [claude.dev](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)
- Escalation rule: "If a check is still failing after three rounds, Claude stops and brings in a human." Verification should be kept "out of reach of the changes they judge." New rules are "reviewed and approved by a human in a PR." — [same](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)

**A practical guide to shipping with Claude Code / "The work after you open a PR" (Addy Osmani, Nov 24, 2026)**
- "You're still the architect of the process, so you're defining what to build, how to build it, and what the bar for merging is." "the person who called the agent is responsible for a change." — [claude.dev](https://claude.dev/blog/the-work-after-you-open-a-pr/)
- "Claude is told never to merge the PR, and Claude Code also constrains the gh and git commands it can run during an unattended turn, preventing direct merging or force-pushing." — [same](https://claude.dev/blog/the-work-after-you-open-a-pr/)
- Escalation: "make small changes and elevate the bigger ones" (redesigns, new APIs, bigger scope, unresolved security issues); "pushes at most 3 times for a given issue, and then reports the attempted solutions"; a PR mid design debate is "your debate to settle." — [same](https://claude.dev/blog/the-work-after-you-open-a-pr/)
- The post gives no guidance on a coordinating or manager session above other agents. — [same](https://claude.dev/blog/the-work-after-you-open-a-pr/)

**How the Claude Code team does code review / "Solving code review at Anthropic" (Osmani, Lunt, Wang; Oct 15, 2026)**
- Target: most PRs "merge with at most one human in the loop, who can be the author." Humans keep "Deciding whether to build it," risky-code review, pattern-setting architecture, and "Reading the evidence." — [claude.dev](https://claude.dev/blog/solving-code-review-at-anthropic/)
- Risk tiers: low risk needs no human "once automated review and security checks are green"; medium needs one person; high needs two. "An agent's approval never counts as a person's." "On an agent-written PR, the person directing the agent counts as one of the required reviewers." — [same](https://claude.dev/blog/solving-code-review-at-anthropic/)
- Agent-on-agent loops: "An agent author and an agent reviewer can keep each other busy indefinitely". One PR "went through more than fifty rounds ... overnight before its author stopped it". After three rounds the reviewer asks the author to reconsider. — [same](https://claude.dev/blog/solving-code-review-at-anthropic/)

**Lessons from Anthropic on building effective human-agent teams (Kristen Swanson, Jun 24, 2026)**
- Humans "often work in the same threads the agents do, but they hold the roles only humans can hold"; "people set the goals and review output." — [claude.com](https://claude.com/blog/building-effective-human-agent-teams)
- Escalation: decisions "with hard tradeoffs always had a human in the loop"; agents were coached to "batch questions to be answered in a single pass"; some teams give one agent the job of batching and elevating the most important items to humans. — [same](https://claude.com/blog/building-effective-human-agent-teams)
- Teams "grant agents autonomy in proportion to demonstrated reliability, then expand it deliberately"; agents compiled a "weekly report" including lessons and missteps. The post describes no formal executive or manager agent layer. — [same](https://claude.com/blog/building-effective-human-agent-teams)

### Inferences
- The Unhobbling guidance ("Avoid fixed sub-agent roles (e.g., roles that mirror your org chart)", "Avoid mandatory delegation") applies directly to a CEO → CTO → PO → dev/review/QA chain. A CTO tier that must hand everything to a PO is mandatory delegation through an org-chart role, which is the pattern with a measured ~55% cost increase and no accuracy gain in Anthropic's (illustrative) test.
- The Fable 5.2 run is the closest analogue to "continue production". It had one lead, state in a shared database plus Git, time reminders, and human oversight outside the team (monitors, block review, restarts). It did not put a human-facing agent above the lead.
- The "one agent that batches and elevates questions to humans" in the human-agent-teams post is the one Anthropic example that resembles an assistant layer. It is an escalation filter, not a management tier, and the PO can do this job itself ("questions that are genuinely theirs").

### Gaps
- The "Safely scaling" post does not describe the lead's context management or any human chat with the lead mid-run.
- No 2026 post directly compares "human talks to the orchestrator" against "human talks to an executive above the orchestrator".

---

## 4. Evidence on extra hierarchy layers: cost, latency, information loss, context pressure

### Takeaway
Every Anthropic source that quantifies coordination finds it expensive: about 15x chat tokens for multi-agent, ~55% for mandatory delegation, ~89% for per-step review, and over 20x for a full planner/generator/evaluator harness against a solo run. Information loss at summarization handoffs is a named failure mode. Context pressure on the lead is real but is now handled by 1M-token windows, compaction and external state rather than by adding layers.

### Cited Findings
- About 15x chat tokens for multi-agent — [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Harness design (Prithvi Rajasekaran, Mar 24, 2026): solo run 20 min / $9 against full harness 6 hr / $200, "over 20x more expensive"; resets add "orchestration complexity, token overhead, and latency"; "every component in a harness encodes an assumption about what the model can't do on its own." With Opus 4.6, sprints were removed and the evaluator moved to one pass at the end. — [Anthropic, Harness design for long-running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps)
- Lossy handoffs: "Each summarization step is lossy" — [Dynamic workflows](https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/). Subagents return "a condensed, distilled summary of its work (often 1,000-2,000 tokens)"; "overly aggressive compaction can result in the loss of subtle but critical context." — [Anthropic, Effective context engineering for AI agents (Sep 29, 2025)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Context is "a finite resource with diminishing marginal returns" (context rot); remedies are compaction, structured note-taking outside the context, and sub-agents. — [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Current Claude Code docs downgrade context pressure: "Most current models have a 1M-token window and compaction happens on its own, so running out is rare". "Use subagents to protect your context window" is now listed as old advice. "Handing the same task to a subagent doesn't make the answer any better. A fresh reviewer does help." A fresh subagent "can end up *slower* than doing the task where you are." — [Claude Code docs, Best practices](https://code.claude.com/docs/en/best-practices)
- `/clear` between unrelated tasks is still advised, "because a focused context gets you better answers and costs less"; every request re-sends the whole conversation. — [Best practices](https://code.claude.com/docs/en/best-practices)
- Agent teams docs: teams "add coordination overhead and use significantly more tokens"; "No nested teams: teammates cannot spawn their own teammates. Only the lead can manage the team"; "Lead is fixed: the main session is the lead for its lifetime." The user can "talk to any teammate directly without going through the lead." Known failure: "Sometimes the lead starts implementing tasks itself instead of waiting for teammates." Advice: "Monitor and steer ... Letting a team run unattended for too long increases the risk of wasted effort." — [Claude Code docs, Agent teams](https://code.claude.com/docs/en/agent-teams)
- Effective harnesses for long-running agents (Nov 26, 2025): a progress file, a JSON feature list and git as state; "work on only one feature at a time"; each session starts by reading progress and git log. The authors say "it's still unclear whether a single, general-purpose coding agent performs best across contexts" compared with specialized agents. — [Anthropic](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)

### Inferences
- A CTO session above the PO adds a handoff (CTO summary → PO), and with it token cost and latency on every human turn. It also cuts the human off from the agent that owns the plan. Claude Code's own architecture works against it: the main session is the fixed lead, and teams cannot nest.
- The real risk of the PO-as-main design is that chat with the human pollutes the orchestrator's context. Anthropic's answer is lean main context (verbose work in subagents), `/clear` between unrelated topics, compaction, and external state, not a new tier. Because the plugin keeps all state in the tracker and git, a PO session can be cleared or restarted cheaply.

### Gaps
- No Anthropic measurement found of a two-level orchestrator stack (executive → orchestrator → workers) against a single orchestrator.

---

## 5. Human approval gates and escalation in long unattended runs

### Takeaway
Anthropic places the human at the start (goal and definition of done), at irreversible steps (merge, deploy, release, high-risk code), and on escalation (repeated failures, design debates, security, hard trade-offs). Questions are batched. Agents are told never to merge on their own, and branch protection enforces it.

### Cited Findings
- Five questions before going unattended. The fifth: "Where does the result go, and who signs off? ... a person approving the merge, the deploy, or anything else you can't take back." "The parts that stay with you are starting it, deciding what 'done' means this time, and approving the merge at the end." Also: "Give it a cap on turns or spend, and have a person approve the result at the end." — [Best practices](https://code.claude.com/docs/en/best-practices)
- "protect `main` with a GitHub branch rule the task can't bypass ... watch the first few runs of anything new before trusting it unattended." — [Best practices](https://code.claude.com/docs/en/best-practices)
- Never merge; escalate the bigger changes; at most 3 pushes per issue — [Shipping guide](https://claude.dev/blog/the-work-after-you-open-a-pr/). Three failed rounds means bring in a human — [Verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/). Risk-tiered human approvals; an agent approval never counts as a person's — [Code review](https://claude.dev/blog/solving-code-review-at-anthropic/)
- Batch questions in one pass; keep a human in the loop on hard trade-offs; widen autonomy as reliability is shown — [Human-agent teams](https://claude.com/blog/building-effective-human-agent-teams)
- Time reminders, a problem-report tool for unattended agents, hard limits as backstops, "keep required approvals" — [Safely scaling](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/); [Unhobbling](https://claude.dev/blog/unhobbling-agent-harnesses/)
- Pause "at checkpoints or when encountering blockers" — [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)

### Inferences (applied to PO vs CTO)
- **Overall reading: the user should talk directly to the PO (orchestrator).** Every primary source puts the human directly above the single lead or orchestrator. The human sets direction, receives escalations and signs off on irreversible actions. No source recommends an executive or assistant agent between the human and the lead, and the Unhobbling post warns against org-chart-shaped roles and mandatory delegation, with cost evidence.
- **Where the plugin diverges from Anthropic guidance:** the PO "merges and pushes" on its own. Anthropic's 2026 guidance keeps merge, deploy and release as human sign-offs, or as rule-based risk tiers enforced outside the agent with branch protection. Low-risk changes can merge on automated checks if the owner allows it. This matters more than the PO-vs-CTO question. Options: human-approved release, or tiered auto-merge enforced by CODEOWNERS and branch protection.
- **What the "CTO" wish is probably about:** a concise status view, batched questions, and keeping the orchestrator's context lean. Anthropic covers these inside the single lead: status from external state (tracker and git), batched escalations, subagents for verbose work, `/clear` and compaction, and time or budget reminders. The PO can provide a CEO/CTO-level "status report" skill or output style without a separate agent tier.
- **When a layer above might be justified:** only if the human runs several independent PO sessions (several products or repos) in parallel and wants one place to view them. Even then, Anthropic's tools for this are UI and tooling (`claude agents` view, cross-session messaging, the board), not another reasoning tier. That case is outside the current plugin's scope.
- **Agent-team specifics:** if the plugin moves to agent teams, the lead is fixed to the main session and teams cannot nest. Making a CTO the main session would push the PO down to teammate level, where it cannot run its own team. This is a structural reason to keep the PO as the main session.

### Gaps
- No primary source measures user satisfaction or outcome quality for "human chats with orchestrator" against "human chats with assistant above orchestrator".
- I did not find the "How the Claude Code team thinks about verification" or "Shipping" posts addressing a manager session above other agents. Both posts say nothing on that topic.
- Secondary coverage (InfoQ, MindStudio) says Claude Code removed over 80% of its system prompt with no measured loss. I did not confirm this in the primary Unhobbling text, so it is not used above.
