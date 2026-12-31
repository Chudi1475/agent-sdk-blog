# what i learned shipping two claude agent sdk projects

two production agents on the [claude agent sdk](https://platform.claude.com/docs/en/agent-sdk/overview), both running on a weekly cron, both saving real time. nine things i wish i had known on day 1.

## 1. CLAUDE.md is the codebase

people treat `CLAUDE.md` as a readme. it isn't. it's the source code the agent reads. every sub-agent inherits it. it's loaded into every turn's context. write it like a senior teammate's onboarding doc: domain rules, brand voice, output contracts, tool selection guidance, anti-patterns.

my CLAUDE.md for the adherence agent is about 60 lines. the orchestrator prompt is 15. that ratio is right.

## 2. sub-agents are context isolation, not just delegation

the marketing pitch for sub-agents is "delegate complex tasks." the real value is **context isolation**. the writer sub-agent never sees stripe pagination details or windsor.ai field names. it sees a JSON bundle and a template. its context stays under 4k tokens at steady state. that's the only reason it produces clean prose instead of dragging API noise into the digest.

## 3. hooks > prompts for invariants

anything you need every time, do in a hook, not a prompt. brand voice → `PostToolUse` hook. injection of context → `UserPromptSubmit` hook. cost tracking → built into the SDK's result message, no hook needed. the prompt is for the variable part of the work.

## 4. observability before scale

i added opentelemetry on day 4 of phase 1. i thought it was overkill for a one-cron-a-week job. it paid for itself the first time the ads analyst started returning 4x expected token counts. one honeycomb query later i knew which tool was the culprit. without traces i would have been guessing for hours.

it costs 90 minutes to add. add it before you need it.

## 5. filesystem-as-context is a real pattern

for the adherence agent, the obsidian vault IS the database. there's no separate "client records" table. the agent reads markdown files. this works because markdown is human-readable, git-trackable, and the schema can evolve without migrations.

it stops working when N gets large enough that you need indexed queries. but for ~50 clients, the local file read is faster than the round trip to any cloud db.

## 6. cost is dominated by context, not output

both agents spend ~85% of their tokens on input, ~15% on output. that's mostly the system prompt + tool results being re-sent every turn. the way you reduce cost is not "make the agent talk less." it's "reduce the number of turns."

this is the entire argument for code execution as a tool. see [post 2](02-code-execution-benchmark.md).

## 7. `bypassPermissions` is fine for trusted, narrow surfaces

i used to think "real" agents must use `canUseTool`. they don't. if your agent only talks to APIs you own, with read-only keys, on a schedule, `bypassPermissions` is the right call. you save the cognitive overhead of writing rules for tools you've already audited at the key level.

the digest agent uses `bypassPermissions`. the adherence agent uses `canUseTool` because it has obsidian write access and a sandbox. match the mechanism to the threat.

## 8. don't ship without a manual trigger

both my workflows have `workflow_dispatch` next to the cron schedule. critical. when stripe rotates a webhook or i ship a new analyst, i don't want to wait a week to find out it broke. one-click re-run is the difference between "agent ops" and "agent prayer."

## 9. the deliverable is a message in a tool you already use

the digest agent posts to slack because slack is where i already look on sunday night. the adherence agent posts to slack and writes to a supabase-backed next.js dashboard, because both surfaces matter (slack for the alert, dashboard for the review queue).

agents that produce output you have to go out of your way to look at do not change behavior. agents that put the output where you already are, do.

## what's next

- phase 3: deploying the adherence agent's sandbox to modal so the obsidian and stripe latency is the bottleneck, not the cron runner.
- a third agent that ingests my linkedin scraper output and triages roles for the swe search. tier-1/2/3 scoring, tailored bullet drafts, supabase-backed application tracker.
- a write-up on the actual ROI: hours-per-week saved before and after, with the dashboard showing the agent runs.

if you want the source, both repos are public:
- [chudifit-digest](https://github.com/Chudi1475/chudifit-digest)
- [chudifit-adherence](https://github.com/Chudi1475/chudifit-adherence)
