# beyond permission prompts: domain-specific tool gating

the default agent SDK permission UX is a popup: "claude wants to run `bash rm -rf node_modules`. allow / deny / always allow." that works for an interactive coding agent. it does not work for a cron job that runs at 3 AM with no one watching.

for production headless runs you have two options:

1. `permissionMode: 'bypassPermissions'`. everything is allowed. fast, simple, terrifying.
2. `canUseTool`: a callback you provide that runs before every tool call. you return `{behavior: 'allow', updatedInput}` or `{behavior: 'deny', message}`. this is the pattern the [oct 2025 anthropic post "beyond permission prompts"](https://www.anthropic.com/engineering) lays out.

i use both, depending on the agent. the digest agent runs `bypassPermissions` because it only talks to read-only APIs i own. the adherence agent runs `canUseTool` because it has obsidian write access and a code execution sandbox.

## what my canUseTool looks like

```ts
export function buildCanUseTool(opts: { allowObsidianWrites: boolean }): CanUseTool {
  const rules: Rule[] = [
    obsidianRule(opts.allowObsidianWrites),
    stripeRule,        // read-only allowed, mutations denied
    supabaseRule,      // typed inserts allowed, raw SQL denied
    codeExecRule,      // allowed with 60s wall-clock cap
    bashRule,          // entirely denied
    fileRule,          // Read/Glob/Grep allowed, Write/Edit denied
    taskRule,          // sub-agent dispatch allowed
  ];

  return async (toolName, input) => {
    for (const rule of rules) {
      const result = rule(toolName, input);
      if (result) return result.decision === 'allow'
        ? { behavior: 'allow', updatedInput: result.updatedInput ?? input }
        : { behavior: 'deny', message: result.reason };
    }
    return { behavior: 'deny', message: `tool ${toolName} not in allowlist` };
  };
}
```

[full file](https://github.com/Chudi1475/chudifit-adherence/blob/main/src/permissions.ts).

three things this gives me that prompt-based instructions don't:

### 1. deterministic enforcement

a prompt saying "do not call execute_sql" is a hint. the model will mostly listen. mostly is not good enough when execute_sql can drop your prod database. `canUseTool` is hard fail.

### 2. hard caps on tool input

the callback sees the tool input before the call runs. i use this to cap `timeout_s` on the code execution tool: if the model passes `timeout_s: 300`, the call is denied with "code execution wall clock capped at 60s" and never reaches the sandbox. the callback could also rewrite the input through `updatedInput` and clip the value silently, but i chose a visible deny: it shows up in the trace, and the model learns the limit from the reason (see 3).

### 3. a deny reason that propagates back to the model

when the callback denies, the SDK surfaces the reason to the model as part of the tool error. the model reads "stripe mutations are blocked; use the typed save_* tools" and pivots. it doesn't retry the denied tool in a loop.

## the asymmetry that matters

my agent has **broad read access** and **narrow audited write access**. the pattern:

| family | reads | writes |
|---|---|---|
| obsidian | allow | deny by default, requires flag at startup |
| stripe | allow | deny (not exposed at all) |
| supabase | allow via typed tools | typed inserts only; raw SQL denied |
| code exec | allow with cap | n/a (code can't escape the sandbox) |

this is on purpose. reads are how the agent learns the world. writes are how it changes it. you want different latencies for adding a read source (zero friction) versus adding a write source (deliberate, audited).

## the thing i nearly got wrong

i originally tried to enforce these rules in CLAUDE.md alone. "do not call execute_sql. do not call obsidian.delete_file unless explicitly authorized." the agent followed about 95% of the time. that 5% is unacceptable in a system that hits real APIs.

prompt-level rules are for taste. mechanism-level rules are for safety. don't conflate them.

## next post

[what i learned shipping two claude agent sdk projects →](04-lessons-learned.md)
