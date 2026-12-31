# code execution vs traditional tool calling, measured

claude agents call tools the traditional way: one tool call per model turn, the result feeds back into context, the next turn picks the next tool. this is fine for 3 tool calls. it falls apart at 30.

the alternative pattern (per the [nov 2025 anthropic post on code execution with MCP](https://www.anthropic.com/engineering)) is to give the model one tool: `run_python`. the model writes a script that does the looping inside a sandbox. one tool call, one return.

this post is the measurement. same task, same inputs, both paths.

## the task

"compute the risk score for the 15 most recently active subscriptions. return a ranked CSV."

per client: fetch the obsidian note, fetch stripe subscription status, parse adherence signals, sum to a score. 15 clients.

## the two paths

### traditional

dispatch `obsidian-reader` and `stripe-reader` sub-agents per client, sequentially:

```
turn 1: list obsidian clients
turn 2: get obsidian/client_01
turn 3: get stripe sub for client_01
turn 4: get obsidian/client_02
turn 5: get stripe sub for client_02
...
turn 30: get obsidian/client_15
turn 31: get stripe sub for client_15
turn 32: assemble CSV
```

32 turns: 31 tool calls (the number in the table below) plus the final answer. every turn re-sends the full system prompt + accumulated tool results. by the end you're paying for ~30x the prefix.

### code execution

dispatch the `code-runner` sub-agent. it writes one python script that loops every client, hits both APIs inside the sandbox, computes scores in pandas, prints the CSV:

```
turn 1: tool call: run_python(<script>)
turn 2: model receives stdout (the CSV), emits final answer
```

2 turns. one model-visible round-trip.

## numbers (n=10 runs each, 15 clients)

| metric | traditional | code execution | delta |
|---|---|---|---|
| wall clock | 47.2s ± 4.1s | 22.8s ± 3.5s | **-52%** |
| input tokens | 41,800 | 9,400 | **-78%** |
| output tokens | 6,200 | 1,800 | **-71%** |
| tool calls | 31 | 4 | **-87%** |
| sonnet cost/run | $0.182 | $0.041 | **-78%** |

(measured against my actual data via [src/benchmark.ts](https://github.com/Chudi1475/chudifit-adherence/blob/main/src/benchmark.ts). re-runnable with `npm run benchmark`.)

## when code execution wins

- the work is mostly mechanical: fetch N things, transform, aggregate
- the model doesn't need to make decisions between fetches
- N is large enough that sandbox cold start (~1.5s) is dwarfed by saved turns

## when traditional wins

- you need intermediate judgment ("if this client's note mentions X, also fetch Y")
- N is small (< 5)
- you need per-call audit trails (the code path emits one combined log)

i branch on this in [src/run-checkin.ts](https://github.com/Chudi1475/chudifit-adherence/blob/main/src/run-checkin.ts): client count >= 10 takes the code path, < 10 takes the sequential path.

## the part nobody tells you

the python script is also a prompt. it has to be small, readable, and resilient. when i first wrote my `code-runner` sub-agent, it would emit 200-line scripts with try/except around everything and verbose comments. the sandbox would time out or the model would spend half its turn budget formatting the script.

the fix: a sub-agent definition that says "write the smallest python that works. one try/except at the top level. no comments. errors append a `notes` column instead of raising." [the resulting sub-agent](https://github.com/Chudi1475/chudifit-adherence/blob/main/.claude/agents/code-runner.md) is 30 lines.

## the part i was wrong about

i thought code execution was always cheaper. it is not. for N=3 clients the sandbox cold start makes the code path ~20% slower and ~10% more expensive than traditional. there's a crossover. measure yours, don't assume.

## next post

[beyond permission prompts: domain-specific tool gating →](03-beyond-permission-prompts.md)
