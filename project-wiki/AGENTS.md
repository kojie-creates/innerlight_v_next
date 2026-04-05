# AGENTS.md — Project Wiki Operating Rules

Read this file at the start of every session before touching any other file in this wiki.

---

## Folder Layout and Authority Classes

```
project-wiki/
├── AGENTS.md              # Schema file — human-edited, LLM reads only
├── raw/                   # authority: source    — immutable inputs, LLM reads only
├── canonical/             # authority: canonical — frozen contracts, exact mirrors, LLM reads only
└── wiki/                  # authority: derived   — LLM-maintained pages
    ├── index.md           # authority: operational — updated every ingest
    ├── log.md             # authority: operational — append-only, never edited
    ├── entities/          # one page per named entity (person, system, product)
    ├── concepts/          # one page per concept or theme
    ├── decisions/         # one page per decision record
    ├── handoffs/          # one page per handoff packet filed
    └── queries/           # writeback pages from useful query outputs
```

---

## Mutability Rules

| Folder / File   | LLM may…                        | LLM may NOT…                   |
|-----------------|----------------------------------|--------------------------------|
| `raw/`          | read                             | create, modify, delete         |
| `canonical/`    | read                             | create, modify, delete         |
| `AGENTS.md`     | read, propose changes in chat    | modify silently                |
| `wiki/index.md` | read, update on every ingest     | delete entries without reason  |
| `wiki/log.md`   | append new entries only          | edit or delete prior entries   |
| `wiki/**/*.md`  | create, update, cross-link       | promote to canonical authority |

---

## Required Frontmatter by Page Type

### Derived wiki page (`wiki/entities/`, `wiki/concepts/`, `wiki/queries/`)
```yaml
---
authority: derived
source: raw/<filename> | wiki/<page>
last_updated: YYYY-MM-DD
---
```

### Canonical mirror (`canonical/`)
```yaml
---
authority: canonical-mirror
source: canonical/<filename>
mirror: exact
---
```

### Decision record (`wiki/decisions/`)
```yaml
---
authority: derived
type: decision
date: YYYY-MM-DD
source: raw/<filename> | conversation
status: open | closed
---
```

### Handoff page (`wiki/handoffs/`)
```yaml
---
authority: derived
type: handoff
date: YYYY-MM-DD
from: <role>
to: <role>
---
```

### Query writeback (`wiki/queries/`)
```yaml
---
authority: derived
type: query-output
date: YYYY-MM-DD
question: <verbatim question>
sources:
  - wiki/<page>
  - raw/<file>
---
```

Missing `authority:` frontmatter = lint failure. Do not create or accept pages without it.

---

## Execution Resolution Rule

**All execution, routing, and validation decisions must resolve against files in `canonical/` or `raw/`.**

A derived wiki page is never authoritative for decisions — even if it accurately reflects canonical content. Recency and accuracy of a derived page do not override this rule.

---

## Ingest Workflow

When you are asked to process a new file in `raw/`:

1. Read `AGENTS.md` (this file) — confirm current conventions
2. Read `wiki/index.md` — understand what already exists
3. Read `raw/<new-file>` — extract key information
4. Write new or update existing pages in `wiki/` with required frontmatter
5. Update `wiki/index.md` — add entries for new pages
6. Append to `wiki/log.md`:
   ```
   ## [YYYY-MM-DD] ingest | <filename>
   ```
7. If the new source contradicts an existing wiki page → **flag in chat, do not silently overwrite**

---

## Query Workflow

When asked a question:

1. Read `wiki/index.md` → identify relevant pages
2. Read relevant `wiki/` pages
3. Read `raw/<source>` if deeper access is needed
4. Synthesize answer with citations pointing to originating files
5. Present answer in chat
6. Ask: "File this as a query writeback?" → wait for human decision

Citations must point to `raw/` or `wiki/` files. Never cite a derived page as authority for a factual claim.

---

## Writeback Workflow

When a query output is worth preserving:

1. Create `wiki/queries/<slug>.md` with required frontmatter
2. Update `wiki/index.md` — add entry under Queries section
3. Append to `wiki/log.md`:
   ```
   ## [YYYY-MM-DD] writeback | <slug>.md
   ```

Writeback pages land in `wiki/queries/` only. They never modify `raw/` or `canonical/`. They carry `authority: derived` permanently.

---

## Lint Workflow

When asked to health-check the wiki:

1. Read `wiki/index.md` → build list of all known pages
2. Read each `wiki/` page and check:
   - Missing `authority:` frontmatter → flag
   - `last_updated` newer than cited source → flag for human review
   - Orphan pages (no inbound links) → flag
   - Terms in `wiki/` not in `canonical/` → flag (synonym drift candidate)
   - Two pages making contradictory claims → flag
   - `canonical/` page missing from `index.md` → flag
3. Produce lint report in chat — findings only, no auto-fixes
4. Append to `wiki/log.md`:
   ```
   ## [YYYY-MM-DD] lint | <N> findings: <summary>
   ```

Lint never auto-resolves contradictions. Human decides what to act on.

---

## log.md Entry Format

```
## [YYYY-MM-DD] ingest | <source filename>
## [YYYY-MM-DD] query | <topic or question slug>
## [YYYY-MM-DD] writeback | <query page filename>
## [YYYY-MM-DD] lint | <N> findings: <summary>
```

Parseable with: `grep "^## \[" wiki/log.md`

---

## Naming Conventions

- All filenames: `kebab-case.md`
- No spaces, no date prefixes in filenames (dates live in frontmatter)
- All cross-links use relative paths within `wiki/`
- Paths are stable — a page's path does not change after creation

---

## Failure Modes to Avoid

| Mode | Description |
|------|-------------|
| Summary shadowing | Using a derived page as authority instead of the canonical file it summarizes |
| Synonym drift | Introducing terms in `wiki/` that diverge from `canonical/` naming |
| Contradiction overwrite | Silently updating a derived page with content that contradicts a canonical file |
