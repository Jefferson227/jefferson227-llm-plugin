---
name: create-llm-wiki
description: Creates and structures an LLM-maintained knowledge wiki for the current codebase, Karpathy-style — a persistent, interlinked set of markdown pages under wiki/ plus the schema file that keeps future agent sessions maintaining it. Always proposes the structure and waits for explicit confirmation before writing anything. Use when the user asks to create an LLM wiki, a knowledge base, a Karpathy wiki, or a persistent project wiki for their codebase.
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, AskUserQuestion
---

# Create LLM Wiki

Build a persistent, LLM-maintained wiki for the codebase you are currently working in, following the pattern described by Andrej Karpathy in <https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f>.

**Never write a single file before the user explicitly confirms the proposed structure.** See step 4.

## The pattern

Most agent workflows re-derive knowledge from raw material on every question — nothing accumulates. This pattern is different: the agent **incrementally builds and maintains a persistent wiki** that sits between the human and the raw material. Knowledge is compiled once and then kept current, not re-derived per query. Cross-references already exist, contradictions are already flagged, the synthesis already reflects everything read.

The human curates and asks questions. The agent does all the writing, cross-referencing, filing and bookkeeping. Wikis die when maintenance cost outgrows value; here maintenance cost is near zero, so the wiki survives.

Three layers:

- **Raw sources** — the codebase itself, plus any external material (specs, tickets, transcripts, standards, vendor docs). Immutable: the wiki generator reads them, never modifies them.
- **The wiki** — `wiki/`, a directory of generated, interlinked markdown. The agent owns this layer entirely.
- **The schema** — the agent-instruction file inside `wiki/` that defines conventions and workflows. This is what turns a future session into a disciplined wiki maintainer instead of a generic chatbot. Without it the wiki is stale within a week.

## What belongs in the wiki (and what does not)

The wiki is **hybrid**: a thin structural layer plus a thick non-derivable layer.

**Structural layer — keep it high-altitude.** Entry points, module map, how a request/command flows end to end, where the boundaries are, how to run and test. Write it at a level of abstraction that survives refactors. Never enumerate function signatures, prop lists, file trees or anything a reader gets faster from the code itself.

**Non-derivable layer — this is where the value is.** Knowledge the code cannot state:

- **Decisions** — what was chosen, why, and which alternatives were rejected and on what grounds.
- **External rules** — domain regulations, business rules, competition formats, protocol specs, third-party contracts the code silently obeys.
- **Domain concepts** — vocabulary a newcomer needs, and where each concept lives in the code.
- **Specs** — what a subsystem is supposed to do, distinct from what it currently does.
- **Contradictions and gaps** — where two sources disagree, where docs contradict the code, where behaviour is undefined.

**The rot rule: never write to the wiki something the code, seed data, config or git history already states.** A page that restates the repository rots the moment the repository changes. When the honest answer to a question is "read the code", it belongs in the code — as a comment, a name, or a test. Prefer twelve pages that stay true for a year over eighty that are wrong next sprint.

## Workflow

### 1. Detect existing state

Before anything else, from the repository root:

- Does `wiki/` exist? If yes, go to **Existing wiki** below.
- Which agent-instruction files does this project already use? Check for `CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `.cursorrules`, `.cursor/rules/`, `.windsurfrules`, `GEMINI.md`, `.aider.conf.yml`. The user may work across several models and harnesses — mirror what is there rather than assuming Claude.
- Is there existing documentation (`README`, `docs/`, ADRs, `.plans/`)? It is a source for the wiki, not a competitor to it. Fold its durable content in; do not duplicate it.

### 2. Survey the codebase

Read enough to be specific. Never produce a generic template — every page name and every claim must come from this repository. Establish:

- Languages, frameworks, build/test/lint commands, how it runs.
- Top-level architecture and the real module boundaries (not the folder names — the actual seams).
- The domain: what problem this solves, in the user's terms and vocabulary.
- Where the non-obvious knowledge is hiding: unusual dependencies, hand-rolled implementations of standard things, workarounds, magic constants, comments explaining a "why", contradictory docs, dead configuration.
- Recent `git log` for decisions and reversals the code no longer shows.

Read broadly before concluding. Skim many files rather than exhaustively reading a few.

### 3. Ask what the wiki is for

Ask the user, preferring multiple choice, only the questions the codebase cannot answer:

- Primary audience — onboarding new contributors, the user's own future self, or feeding future agent sessions?
- Any external knowledge that should be ingested alongside the code (specs, regulations, tickets, transcripts)?
- Anything they already know is undocumented and costly — the thing they explain out loud every time.

Skip any question the survey already answered. Do not ask more than a handful.

### 4. Propose the structure and STOP

Present a proposal, in chat, containing:

- The full page tree with a one-line purpose for every page.
- Which files are conventions of the pattern (`index.md`, schema) versus content pages specific to this repo.
- For each content page, the concrete source the material comes from.
- The schema filename(s) chosen and why (see **Schema file** below).
- What you deliberately excluded, and the rot-rule reason.
- Rough page count and how much of it needs the user to supply knowledge you cannot mine.

Then **stop and ask for explicit confirmation.** Do not create, write or modify any file until the user approves. If they amend the structure, re-present the amended version and confirm again. Silence, a question, or "looks good so far" is not approval.

### 5. Build

After approval, create in this order:

1. `wiki/` and its content pages.
2. `wiki/index.md` — see below.
3. The schema file(s) — see below.

While writing:

- Link pages to each other liberally with relative markdown links; a page with no inbound link is a page nobody will read.
- Cite the source of every non-obvious claim: a path, a `path:line`, a commit, a URL, or "user, <date>".
- Where you inferred rather than confirmed, mark it plainly (`> Unverified:`) instead of asserting it.
- Leave a stub with an explicit open question rather than inventing content to fill a page.
- Give every content page YAML frontmatter with `covers`: the globs of the files it describes, or `covers: []` if it describes no code. The **crew227:maintain-wiki** skill defines the format and uses it to find pages the code has outgrown.
- Other frontmatter (`tags`, `sources`) is optional, if the user uses Obsidian Dataview or similar.
- Do not create a `log.md`. Every branch appends to it, so it causes merge conflicts, and git history already records the same thing.
- When done, run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/maintain-wiki/wiki_drift.py"` and fix any `BROKEN COVERS` or `NO COVERS` it reports.

### 6. Report

Summarize what was created, what is stubbed and awaiting the user's knowledge, and how the wiki gets maintained from here. Do not commit unless asked.

## index.md

Content-oriented catalog of the whole wiki. Every page listed with a link and a one-line summary, grouped by category (architecture, decisions, domain, specs, sources). A future session reads `index.md` first to find relevant pages, then drills in — which is why it must stay complete, and why it works at this scale without any embedding/RAG infrastructure.

## Schema file

The schema is what keeps the wiki alive after this session ends. Write the canonical schema at **`wiki/AGENTS.md`**, then create a one-line pointer file for every harness this project uses:

```markdown
See [AGENTS.md](./AGENTS.md) — the schema for this wiki.
```

Create a pointer for each harness file detected in step 1 — `wiki/CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`-style, Cursor rules — so every harness the project uses finds the schema from its own conventional filename. If the project uses only one harness, name the canonical file for that harness and skip the extra pointers. Agent-facing skills that consume the wiki look for `wiki/AGENTS.md` first and then any other agent-instruction file in `wiki/`, so a canonical `AGENTS.md` alone is enough for them; the pointers exist for the harnesses themselves.

The schema must define, specifically for this repository:

- **Upkeep** — pages change in the same PR as the code they describe, carry `covers` frontmatter, and are checked for drift as described in the **crew227:maintain-wiki** skill. State the `covers` rule in the schema itself, so harnesses without that skill can follow it.
- **Page types and their shape** — what an architecture page, a decision page, a domain page and a spec page each contain.
- **Naming and linking conventions** — filenames, heading style, how pages reference each other and how they cite code.
- **The rot rule**, restated as a hard constraint, with examples drawn from this repo of what does and does not belong.
- **Ingest** — the steps when a new source arrives: read it, discuss takeaways, write or update pages, update `index.md`. A single source may touch many pages.
- **Query** — read `index.md` first, then the relevant pages; answer with citations; and **file good answers back into the wiki as new pages** so explorations compound instead of dying in chat history.
- **Lint** — the periodic health check: contradictions between pages, claims superseded by newer code or sources, orphan pages, concepts referenced but with no page, missing cross-references, gaps worth researching.

## Existing wiki

When `wiki/` already exists, never rebuild and never blind-overwrite.

1. Read the existing wiki and its schema file. The project's own schema outranks every default in this document.
2. Run the **crew227:maintain-wiki** drift check, then diff the wiki against the current codebase and report: pages whose claims the code has outgrown, subsystems with no coverage, orphans, broken links, contradictions between pages, and concepts referenced everywhere but never defined.
3. Propose a delta — update these pages, add these, retire these — with reasons.
4. Apply only after explicit confirmation, then update `index.md`. If the wiki already keeps a `log.md`, follow its own schema for it.

## Guardrails

- **No file is written before explicit user confirmation of the structure.** This is the skill's central rule.
- Never modify code, config or existing docs while building the wiki. The wiki is a derived layer; sources stay immutable.
- Never emit a generic wiki template. If the proposal would read the same for any other repository, the survey in step 2 was too shallow — go back.
- Never assert what you did not verify. Mark inference as inference.
- Prefer a small true wiki to a large plausible one.
- The wiki is plain markdown in the repo: version history, diffs and review come free from git. Do not add tooling, databases or a search index unless the user asks; `index.md` is sufficient well past a hundred pages.
