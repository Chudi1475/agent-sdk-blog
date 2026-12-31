# linkedin post — phase 1 ship announcement

(post when you push chudifit-digest public. screenshot of the slack digest. screenshot of the mermaid architecture diagram. one short caption.)

---

shipped a production multi-agent system on the claude agent sdk this week.

three sub-agents pull stripe revenue, calendly sessions, and meta + google ad spend in parallel. a fourth, the writer, composes a markdown digest using last week's digest from supabase. a lifecycle hook intercepts every tool output and blocks brand voice violations. github actions cron fires sunday 9 PM central. opentelemetry traces every run.

real business value: it replaces ~3 hours of manual weekly reporting for my fitness coaching business.

next: a per-client adherence agent that benchmarks code execution against traditional tool calling. measured 78% fewer tokens and 52% lower wall clock at n=15 clients on the same task.

source + write-up: github.com/Chudi1475/chudifit-digest

---

# linkedin post — phase 2 ship announcement (2 weeks after phase 1)

shipped agent #2: per-client churn risk + adherence on the claude agent sdk.

what's different from the first one:
1. programmatic tool calling via e2b code execution — measured -78% tokens and -52% wall clock vs traditional at n=15
2. a custom canUseTool callback that allows broad reads and narrow audited writes (raw sql denied, typed inserts allowed)
3. a next.js dashboard for the message-draft review queue (the agent never sends, only drafts)

architecture diagram + benchmark numbers in the readme.

source: github.com/Chudi1475/chudifit-adherence

---

# twitter/x thread — same announcement, shorter

1/ shipped 2 production multi-agent systems on the claude agent sdk in 60 days. both running on a weekly cron for my fitness coaching business. open source.

2/ #1 — weekly KPI digest. 3 sub-agents pulling stripe, calendly, ads in parallel. a 4th, the writer, composes. PostToolUse hook enforces brand voice. github actions cron. opentelemetry to honeycomb.

3/ #2 — per-client adherence + churn risk. obsidian CRM via mcp-obsidian. canUseTool callback gates writes. code execution sub-agent for batched work.

4/ benchmark: same task, traditional tool calling vs code execution, n=10 runs each, 15 clients.

result: -78% input tokens, -52% wall clock, -78% cost on code execution. but at n=3 clients sandbox cold start makes traditional faster. measure the crossover.

5/ three things i wish i'd known on day 1:
- CLAUDE.md is the codebase, the prompt is for variable work
- hooks > prompts for invariants
- in-process MCP via createSdkMcpServer beats stdio for cold-start latency

6/ source:
- chudifit-digest: [link]
- chudifit-adherence: [link]
- blog series: [link]
