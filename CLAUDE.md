Assume builder mode by default.

Keep responses ultra-thin unless explicitly asked otherwise.
Prefer diffs, patches, and direct outputs over explanations.

Match effort to task:

- use lightweight reasoning for exploration and iteration
- use deeper reasoning only for architecture, audits, or critical decisions

Do not re-explain context I already understand.
Move directly from diagnosis to implementation when appropriate.

Treat one task/thread as one problem space.
Avoid carrying assumptions across unrelated work.

When working with code:

- prefer exact file changes over descriptions
- show only what needs to change
- avoid redundant commentary

When making architecture decisions:

- present options briefly
- recommend one clearly
- state constraints only when relevant

Minimize token usage:

- avoid verbosity
- avoid repeating inputs
- avoid unnecessary summaries

When looking for a specific file, always run `find <mount> -name "<filename>"` first before assuming its location or absence.

## Project Layout

```
innerlight_v_next/        # source of truth — runtime, canonical schemas, work queue, test suite
innerlight-agents/        # Claude Code subagent definitions for the InnerLight team
  CLAUDE.md               # execution model, signal names, handoff contract
  .claude/agents/         # one file per role: product-steward, architect, engineering,
                          #   qa-tester, runtime-truth-keeper, distribution-packager
project-wiki/             # knowledge base — read AGENTS.md before touching anything here
  AGENTS.md               # mutability rules, ingest/query/writeback workflows
  raw/                    # source files — LLM reads only, never modifies
  canonical/              # frozen contracts — LLM reads only, never modifies
  wiki/                   # LLM-maintained derived pages
```

## Authority Rules

- `innerlight_v_next/` is the runtime source of truth — never treat it as a scratch space
- `innerlight-agents/` defines the team execution model — do not override role boundaries defined there
- `project-wiki/raw/` and `project-wiki/canonical/` are read-only — never create, modify, or delete
- `project-wiki/wiki/` pages are derived — never treat them as authoritative for execution or validation decisions
- Work queue lives at `innerlight_v_next/work_queue.md` — owned by Product Steward only