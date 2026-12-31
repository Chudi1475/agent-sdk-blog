#!/usr/bin/env python3
"""Docs check for this repo. Run: python3 scripts/check_docs.py

1. Every relative markdown link points at a file that exists, and every
   #anchor matches a heading in the target file.
2. Statements that were found to contradict the linked source code (or
   another file in this repo) do not come back. Each entry says where the
   fact comes from. Source repos were checked at:
     Chudi1475/chudifit-digest     f8928fd
     Chudi1475/chudifit-adherence  45c4887

Exits 1 on any problem. Standard library only, no network.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# (file, regex that must NOT match, why)
FOUR_PARALLEL = (
    "chudifit-digest has four sub-agents: three analysts (stripe, calendly, ads) "
    "dispatched in parallel by src/run-digest.ts, then digest-writer, which reads "
    "the previous digest from supabase. post 1 and interview-prep.md say the same"
)
CONTRADICTIONS = [
    ("02-code-execution-benchmark.md", r"turn 31: assemble CSV",
     "the listing's own pattern puts client_N at turns 2N and 2N+1, so client_15's stripe "
     "fetch is turn 31 and assembly is turn 32 (31 tool calls, as in the table)"),
    ("01-building-multi-agent-system.md", r"orchestrator prompt is now ~30 lines",
     "chudifit-digest src/run-digest.ts PROMPT is 10 lines; youtube script says 12 for the same prompt"),
    ("youtube-walkthrough-script.md", r"show the file\. ~80 lines",
     "chudifit-digest CLAUDE.md (the file shown in this segment) is 55 lines"),
    ("youtube-walkthrough-script.md", r"orchestrator's prompt is 12 lines",
     "chudifit-digest src/run-digest.ts PROMPT is 10 lines"),
    ("04-lessons-learned.md", r"adherence agent is 80 lines\. the orchestrator prompt is 12",
     "chudifit-adherence CLAUDE.md is 58 lines; src/run-checkin.ts PROMPT is 15 lines"),
    ("interview-prep.md", r"four sub-agents pull from stripe, calendly, ad networks, and supabase in parallel", FOUR_PARALLEL),
    ("linkedin-post.md", r"four sub-agents pull stripe revenue, calendly sessions, meta \+ google ad spend, and supabase state in parallel", FOUR_PARALLEL),
    ("linkedin-post.md", r"4 sub-agents pulling stripe, calendly, ads, supabase in parallel", FOUR_PARALLEL),
    (
        "03-beyond-permission-prompts.md",
        r"silently clips it to 60",
        "chudifit-adherence src/permissions.ts codeExecRule denies timeout_s > 60 "
        "with 'code execution wall clock capped at 60s'; it never rewrites the input",
    ),
    (
        "03-beyond-permission-prompts.md",
        r"stripe mutations are blocked; use the typed save_\* tools",
        "permissions.ts has two separate reasons: stripeRule says 'stripe mutations are "
        "blocked', supabaseRule says 'raw sql is blocked; use the typed save_* tools'",
    ),
]


def slug(heading: str) -> str:
    h = heading.strip().lower()
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def check_links(files):
    problems = []
    headings = {
        p: {slug(m.group(1)) for m in re.finditer(r"^#+\s+(.*)$", p.read_text(encoding="utf-8"), re.M)}
        for p in files
    }
    for p in files:
        text = re.sub(r"```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)
        for m in re.finditer(r"\]\(([^)\s]+)\)", text):
            url = m.group(1)
            if re.match(r"[a-z][a-z0-9+.-]*:", url):
                continue  # external link
            path, _, anchor = url.partition("#")
            target = (p.parent / path).resolve() if path else p
            if not target.exists():
                problems.append(f"{p.name}: link to missing file {url}")
            elif anchor and target.suffix == ".md" and anchor not in headings.get(target, set()):
                problems.append(f"{p.name}: link to missing anchor {url}")
    return problems


def check_contradictions():
    problems = []
    for name, pattern, why in CONTRADICTIONS:
        text = (ROOT / name).read_text(encoding="utf-8")
        for m in re.finditer(pattern, text):
            line = text.count("\n", 0, m.start()) + 1
            problems.append(f"{name}:{line}: '{m.group(0)}' contradicts the source ({why})")
    return problems


def main():
    files = sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)
    problems = check_links(files) + check_contradictions()
    for p in problems:
        print("FAIL", p)
    print(f"{len(files)} files, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
