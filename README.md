# agent sdk blog series

four posts on shipping production agents with the claude agent sdk, plus interview prep, resume bullets, and social copy. paired with two open source projects you can fork.

## posts

1. [building a production multi-agent system on the claude agent sdk](01-building-multi-agent-system.md) — the phase 1 ship writeup
2. [code execution vs traditional tool calling, measured](02-code-execution-benchmark.md) — measured numbers, n=10, 15 clients
3. [beyond permission prompts: domain-specific tool gating](03-beyond-permission-prompts.md) — canUseTool patterns
4. [what i learned shipping two claude agent sdk projects](04-lessons-learned.md) — nine lessons

## associated repos

- [chudifit-digest](https://github.com/Chudi1475/chudifit-digest) — phase 1, weekly KPI multi-agent
- [chudifit-adherence](https://github.com/Chudi1475/chudifit-adherence) — phase 2, per-client adherence + code execution + dashboard

## portfolio assets

- [youtube walkthrough script](youtube-walkthrough-script.md) — 8-10 min one-take walkthrough
- [resume bullets](resume-bullets.md) — three variants (ML platform, senior SWE, "this person ships")
- [interview prep](interview-prep.md) — 60-sec pitch, 5-min system design, three STAR stories
- [linkedin / x copy](linkedin-post.md) — ready-to-post announcements

## how to use this repo

1. ship phase 1 ([chudifit-digest](https://github.com/Chudi1475/chudifit-digest))
2. post the phase 1 linkedin announcement from [linkedin-post.md](linkedin-post.md)
3. publish post 1 + post 2 to dev.to / medium / your own blog
4. ship phase 2 ([chudifit-adherence](https://github.com/Chudi1475/chudifit-adherence))
5. record the youtube walkthrough using [the script](youtube-walkthrough-script.md)
6. publish posts 3 and 4
7. update resume from [resume-bullets.md](resume-bullets.md)
8. use [interview-prep.md](interview-prep.md) for the calls

## checks

`python3 scripts/check_docs.py` checks that relative links and anchors resolve and that statements already found to contradict the linked source code do not come back. standard library only, no network.
