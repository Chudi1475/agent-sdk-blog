# resume bullets — agent sdk projects

three sets of bullets, depending on which kind of role you're applying to. all numbers are from honeycomb traces + supabase agent_runs, swap in your actual measured values.

## variant A — for ML platform / AI infra teams (anthropic, openai, modal, e2b, together, replicate)

**chudifit-digest** — production multi-agent system on the claude agent sdk
- shipped a 4-sub-agent weekly KPI reporting system; orchestrator dispatches parallel analyst sub-agents pulling from stripe, calendly, windsor.ai, persisting to supabase
- implemented in-process MCP servers via `createSdkMcpServer`, cutting per-run startup from ~800ms to ~50ms vs. external stdio MCP processes
- enforced brand voice as a `PostToolUse` hook returning `{decision: 'block'}` on violations, making style a hard constraint instead of a prompt suggestion
- instrumented end-to-end with opentelemetry → honeycomb; surfaced a 4x token regression in the ads analyst within one trace query

**chudifit-adherence** — per-client adherence + churn-risk agent with code execution
- built a programmatic-tool-calling path via E2B sandboxed python execution; measured **-78% input tokens / -52% wall clock / -78% cost** vs. traditional tool calling on a 15-client run (n=10, see repo)
- implemented a `canUseTool` callback enforcing a typed allowlist; deny reasons propagate to the model as tool errors, eliminating retry loops on denied operations
- read-only filesystem CRM via local mcp-obsidian; orchestrator branches between sequential and code-execution paths based on N
- shipped a read-only next.js dashboard backed by supabase for the message-draft review queue

## variant B — for senior SWE / fullstack roles (salesforce, intuit, adobe, mid-tier)

**chudifit weekly digest agent**
- automated 3 hours/week of manual business reporting by building a multi-agent system that pulls revenue, scheduling, and ad metrics, then composes a slack digest
- typescript + node 22, github actions cron, supabase postgres, slack web api; deployed in 4 weeks
- enforced output style via lifecycle hooks (`PostToolUse`) and persisted run metrics via opentelemetry; all traces queryable in honeycomb

**chudifit adherence agent**
- second production agent: per-client risk scoring using local obsidian crm + stripe payment status as inputs
- next.js read-only dashboard with revalidate-tagged server components for the review queue and run history
- domain-specific permission machinery (typed allowlist via `canUseTool`); raw SQL denied at the boundary, typed inserts allowed
- deployable to github actions, modal, or self-hosted via the included `modal/deploy.py`

## variant C — for the "this person ships" framing (any role)

- two production multi-agent systems on the claude agent sdk, both running unattended on a weekly cron, both saving measurable time for a real business (chudifit llc)
- shipped from idea to production in 30 days each; full source public ([chudifit-digest](https://github.com/Chudi1475/chudifit-digest), [chudifit-adherence](https://github.com/Chudi1475/chudifit-adherence))
- benchmarked code execution vs traditional tool calling on identical tasks; measured 78% token reduction and 52% wall-clock reduction at N=15 ([writeup](https://github.com/Chudi1475/agent-sdk-blog/blob/main/02-code-execution-benchmark.md))
- 4 published technical posts on shipping production agents with current tooling

## interview hooks (one-liner version for resume tagline / linkedin headline)

- shipping multi-agent systems on the claude agent sdk · benchmarking code execution vs tool calls · automating a real business with the same tooling i'd build with at work
