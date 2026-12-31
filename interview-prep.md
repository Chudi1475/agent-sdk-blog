# interview prep — agent sdk projects

three things you walk into every interview with: a 60-second pitch, a 5-minute system design, and three STAR stories.

## 60-second pitch

"i built a multi-agent system on the claude agent sdk that automates weekly KPI reporting for my fitness coaching business. three analyst sub-agents pull from stripe, calendly, and ad networks in parallel, then a fourth, the writer, composes a digest using last week's digest from supabase. lifecycle hooks enforce brand rules. it runs on a github actions cron and posts to slack. opentelemetry traces every run.

then i built a second agent that uses code execution for batched data work and measured it against traditional tool calling on the same task: 78% fewer tokens, 52% faster wall clock at n=15 clients. that one also has a custom permission callback that gates writes, and a next.js dashboard for the message-draft review queue.

both are running in production. both are public on github."

## system design — chudifit-digest walkthrough (5 min)

start with the box-and-arrow diagram from ARCHITECTURE.md. work outside in.

**1. the surface (30s)**
"the deliverable is a slack message at 9 PM CT sunday. one message. < 4000 chars. five sections in a fixed order. that constraint shapes everything downstream."

**2. the trigger (15s)**
"github actions cron. `workflow_dispatch` for manual reruns. no separate scheduler needed."

**3. the orchestration (90s)**
"a single node process. the SDK's `query()` is the main loop. four sub-agents defined as filesystem markdown in `.claude/agents/`. the orchestrator dispatches three of them in parallel via the Task tool, waits, then dispatches the writer with the bundle.

i could've made this one big prompt. i didn't, because sub-agents are context isolation: the writer doesn't need to see stripe pagination details, just the JSON. context isolation is what keeps the writer's prose clean."

**4. the tool layer (60s)**
"four in-process MCP servers via `createSdkMcpServer`. one per data source. each exposes 2-3 typed tools. all run in the same process, no stdio overhead. i'd switch to external stdio MCP only if a tool needed to be shared across agents."

**5. the hook layer (30s)**
"one `PostToolUse` hook. intercepts every tool result, blocks if it contains em dashes, exclamation points, or AI attribution. block reasons propagate back to the model, so it retries the turn with the violation note. this is the only way i found to enforce brand voice deterministically."

**6. observability (30s)**
"opentelemetry → honeycomb. every run has spans for: agent.run, each tool call, each sub-agent dispatch. attributes include input/output tokens, cost, duration. the supabase agent_runs table is the cheap-and-cheerful version for the dashboard."

**7. failure modes (30s)**
"a tool returns an error: surfaced in the analyst's JSON under `errors[]`. the writer renders the gap explicitly. the digest is never silently incomplete. brand-rules blocks: retry with the violation note, bounded by maxTurns. slack post fails: the digest is already in supabase, idempotent per-week via the `digests.week_label` index."

**8. what i'd change at scale (15s)**
"swap the orchestrator + sub-agent pattern for code execution once N data sources gets above ~6. the per-turn context overhead starts to dominate."

## STAR stories

### story 1: shipping under self-imposed deadline

**situation.** sept 2025 the claude agent sdk launched. i'd been doing weekly business reporting manually, ~3 hours/week. i set a 30-day deadline to ship a production agent that automated it, partly to learn the SDK, partly because i wanted the time back.

**task.** ship a multi-agent system pulling from stripe, calendly, windsor.ai, and supabase, on a weekly cron, deployed.

**action.** broke it into four weeks. week 1 was reading + the minimal one-tool hello world. week 2 was the first custom tool (stripe revenue) + a brand-rules hook + the CLAUDE.md playbook. week 3 added the other three data sources, defined the four sub-agents as filesystem markdown, ran the full pipeline end-to-end. week 4 was github actions cron, slack delivery, otel, public github readme.

**result.** shipped on day 28. it's been running every sunday since. saves ~3 hours/week of manual pulling. catches errors faster (the otel trace caught a 4x token regression in the ads analyst the first week).

**what i'd do differently.** i over-built the orchestrator prompt before realizing CLAUDE.md was the right place for domain rules. cost me ~4 hours of prompt iteration in week 2.

### story 2: a debugging story

**situation.** the digest agent started silently truncating numbers in week 3. the slack message showed revenue figures that didn't match supabase.

**task.** figure out why, fix it, make sure it can't happen again.

**action.** opened the otel trace for the bad run. saw the writer's input was correct (the analyst JSON had the right numbers). saw the writer's output was wrong. realized the brand-rules hook was matching on the dollar amount including a hyphen in the negative-delta sentence, treating `-12%` as an en-dash and blocking the turn. the model rewrote, dropping the number to avoid the rule.

**result.** narrowed the en-dash regex to require word boundaries: `\B–\B` instead of just `–`. added a test that runs the digest writer against a fixture with a negative-delta number. shipped within the hour.

**lesson.** when a hook blocks, the model's recovery behavior can mask the original bug. log every hook block to otel, not just to stdout.

### story 3: a measurement story

**situation.** for the adherence agent, i had a design choice: sequential sub-agents per client (traditional tool calling) or one python script in a sandbox (code execution). every blog post says code execution is faster. i wanted my own number.

**task.** measure both paths on the same task with the same inputs, n=10 runs each.

**action.** built `src/benchmark.ts`. same prompt, two execution constraints. captured wall clock, input tokens, output tokens, tool call count, cost. ran 10x of each.

**result.** at n=15 clients: 52% faster wall clock, 78% fewer tokens, 78% lower cost on the code execution path. but at n=3 clients the sandbox cold start made code execution 20% slower. the orchestrator now branches on client count: <10 sequential, >=10 code execution.

**lesson.** "x is always faster" is rarely true. measure the crossover.

## questions you'll likely get

**"why claude agent sdk vs langchain / mastra / vercel ai sdk?"**
- the filesystem-as-context pattern (CLAUDE.md, .claude/agents/, skills/) is uniquely clean here. you can git-track every prompt change.
- in-process MCP via `createSdkMcpServer` is a smaller surface than langchain's tool wrappers
- hooks at the SDK level give you deterministic enforcement, not just middleware

**"how do you handle credentials in CI?"**
- github actions repo secrets, scoped to the workflow. service role keys for supabase. read-only stripe restricted keys with only the endpoints i need. no env file in the repo.
- for modal: `modal.Secret.from_name(...)` per service.

**"what's the failure recovery story?"**
- per-tool: typed errors surfaced into the analyst JSON, never silently dropped
- per-run: status in `agent_runs` table is `ok | partial | failed` with notes
- per-cron: github actions retries are off by default; i prefer a manual rerun than a silent retry that masks the cause

**"what would you build next?"**
- swap the python sandbox to long-lived modal containers so the obsidian/stripe round trips are LAN-fast
- a third agent for the job search itself: tier-scored linkedin scraper input, tailored resume bullets per role, application tracker in supabase
- a write-up of the actual hours-saved ROI with the dashboard as the receipt
