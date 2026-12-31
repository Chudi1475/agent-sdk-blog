# youtube walkthrough: chudifit-digest, end to end

target length: 8-10 min. one take. no edits beyond title cards.

## opener (0:00-0:30)

"i built a multi-agent system on the claude agent sdk that automates my weekly business reporting. four sub-agents, four custom tools, a brand-voice enforcement hook, and a github actions cron. in the next ten minutes i'm going to walk through the architecture, show you a real run, and explain three decisions that mattered."

## the problem (0:30-1:30)

show screenshot of a manual sunday-night session: a notes file with revenue numbers, a calendly tab, a stripe tab, a windsor.ai tab. "this is what my sunday used to look like. 2-3 hours pulling numbers and writing a digest to myself. small business stuff."

## the architecture (1:30-3:30)

open the ARCHITECTURE.md mermaid diagram. trace the flow:
1. cron fires sunday 9 PM CT
2. orchestrator reads CLAUDE.md + the weekly-digest skill
3. dispatches three analysts in parallel via Task tool
4. each analyst calls its in-process MCP server
5. writer composes from a markdown template
6. brand-rules hook intercepts every tool output
7. orchestrator saves to supabase + posts to slack
8. otel exports every span to honeycomb

key callouts:
- "every analyst is a markdown file in `.claude/agents/`. that's it. no code."
- "the writer never sees stripe pagination. it sees a JSON bundle and a template."
- "the brand-rules hook means i can't accidentally ship an em dash."

## live demo (3:30-6:30)

open terminal. run:
```bash
npm run agent -- "give me last week's stripe revenue"
```

talk through what's happening: orchestrator dispatches stripe-analyst, sub-agent calls `mcp__stripe__revenue`, hook checks the result, model formats the response. show the tokens-and-cost line at the end.

then:
```bash
npm run digest
```

let it run for ~30 seconds. while it runs, switch to the architecture diagram and narrate the flow. show the slack message appearing. open supabase, show the row.

## three decisions that mattered (6:30-9:00)

### "i put everything in CLAUDE.md"

show the file. ~55 lines. "this is what every sub-agent reads. domain rules, brand voice, output contract. the orchestrator's prompt is 10 lines. that's the right ratio."

### "brand voice as a hook, not a prompt"

open `src/hooks/brand-rules.ts`. "this is 30 lines. it intercepts every tool output, checks for em dashes and AI attribution, blocks if it finds them. the model has to rewrite. trying to enforce this in a prompt is whack-a-mole. as a hook it's a hard constraint."

### "in-process MCP servers, not external"

open `src/agent.ts`. point at `mcpServers: { stripe: stripeServer, ... }`. "these are created with `createSdkMcpServer`. they run inside the same node process. zero startup overhead. you only need external MCP servers when a tool needs to be reachable from multiple agents."

## closer (9:00-end)

"two repos, both public. links in the description. if you want the second one — a per-client adherence agent that uses code execution for batched data work — it's at [chudifit-adherence](https://github.com/Chudi1475/chudifit-adherence) and the benchmark numbers vs traditional tool calling are in the README. peace."

## description / links

```
source: https://github.com/Chudi1475/chudifit-digest
sibling project (phase 2): https://github.com/Chudi1475/chudifit-adherence
blog series: https://github.com/Chudi1475/agent-sdk-blog

00:00 the problem
01:30 architecture walkthrough
03:30 live demo
06:30 three decisions that mattered
09:00 closer
```
