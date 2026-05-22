# building a production multi-agent system on the claude agent sdk

i run a small fitness coaching business. every monday i used to spend 2-3 hours pulling stripe revenue, calendly sessions, meta and google ad spend, and writing a digest to share with myself in slack. it was the kind of busywork that should not exist.

so i built one. four sub-agents, four custom MCP tools, a brand-voice hook, a github actions cron. it has been running every sunday at 9 PM central for two weeks. this is what i learned.

## the shape

```
orchestrator
  ├─ stripe-analyst       (revenue, refunds, MRR, churn)
  ├─ calendly-analyst     (booked, held, no-shows)
  ├─ ads-analyst          (meta + google via windsor.ai)
  └─ digest-writer        (composes markdown from the bundle)

hooks:
  PostToolUse → brand-rules (block em dashes, AI attribution, hype)
```

the three analysts run in parallel via the `Task` tool. the writer runs after. every tool result passes through a `PostToolUse` hook that blocks em dashes, exclamation points, and any vendor name slipping through.

## what i'd do differently if starting over

**start with the hook, not the tools.** my brand-voice hook took 20 minutes to write and saved hours of prompt iteration. trying to enforce voice in a system prompt is whack-a-mole. enforcing it in a `PostToolUse` hook that returns `{decision: 'block', reason: ...}` is a hard constraint the model has to satisfy. by the time the writer's text reaches me, it has been re-rolled until clean.

**put domain rules in CLAUDE.md, not in the orchestrator prompt.** week 2, my prompt was 400 lines. it kept growing. eventually i moved everything that wasn't run-specific (week definition, brand voice, sub-agent map, output contract) into `CLAUDE.md`. the orchestrator prompt is now ~30 lines. CLAUDE.md is the playbook every sub-agent inherits via the `settingSources: ['project']` option.

**sub-agents as filesystem markdown, not inline objects.** the SDK lets you define sub-agents two ways: via the `agents` field in code, or by dropping a markdown file in `.claude/agents/`. file-based ones are way easier to iterate on. you don't have to redeploy to change a sub-agent's instructions. git history tracks every prompt change.

**don't fight the SDK's permission model.** `bypassPermissions` for cron jobs that run in CI under my own keys. `canUseTool` for production-style runs where i want every tool call to go through a typed allowlist. for the digest agent, `bypassPermissions` is fine. for the adherence agent (next post), it absolutely is not.

## the boring infra that mattered

- **opentelemetry from day one.** added it in 90 minutes via `@opentelemetry/sdk-node` + `OTLPTraceExporter`. now every run's input tokens, output tokens, cost, and per-tool duration is queryable in honeycomb. cost surprise: the ads analyst was using 4x more tokens than expected because windsor was returning full daily breakdowns instead of the weekly aggregate. caught it in one trace query.
- **github actions cron with workflow_dispatch.** the schedule runs sunday 9 PM CT. `workflow_dispatch` lets me trigger a one-off from the UI when stripe changes a webhook or i ship a new analyst. critical for debugging without waiting a week.
- **supabase as the persistence layer.** every digest gets a row. the writer reads last week's digest before composing so it can frame deltas correctly. simple postgres + a `week_label` index is plenty.

## the part i was wrong about

i initially built each MCP tool as its own external process. the SDK supports both stdio and in-process MCP servers via `createSdkMcpServer`. i thought "real" architecture meant separate processes. it does not. for a cron job that runs once a week, spinning up four processes adds ~800ms of cold start and gains zero isolation (they're all running in the same CI runner). in-process is the right default. switch to external only when you need a tool to be reachable from multiple agents.

## what's in the repo

[Chudi1475/chudifit-digest](https://github.com/Chudi1475/chudifit-digest). full source, schema, ci workflow, architecture diagram. fork and replace the stripe/calendly/windsor pieces with your own data sources and you have a digest agent for your own business in an afternoon.

## next post

[code execution vs traditional tool calling, measured →](02-code-execution-benchmark.md)
