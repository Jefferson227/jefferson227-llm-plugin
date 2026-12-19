---
name: maintain-wiki
description: Keeps a repository's wiki/ pages true to the current implementation. Defines what gets documented, when pages change, who in the crew does it, and how to detect pages the code has outgrown. Use when asked to audit, check, refresh or update the project docs or wiki, or when finishing a change in a repo that has a wiki/ folder. To create a wiki from scratch use create-llm-wiki.
---

# Maintain Wiki

`wiki/` is a small set of pages explaining how the project works **as implemented today**. It lives in the repository, so documentation changes travel in the same branch and PR as the code.

**No `wiki/` folder at the repository root? Stop: none of this applies.** Never create one unless the user asks.

If the wiki has its own schema (`wiki/AGENTS.md`, or another agent-instruction file in `wiki/`), it outranks this file on page types, naming and style.

## What gets documented

Document what a newcomer needs and cannot get quickly from one file:

- how the parts fit together, and where the boundaries are
- the main flows, end to end
- domain concepts and external rules
- decisions: what was chosen, why, and what was rejected
- how to set up, run and test

Do not document function signatures, file trees, prop lists, dependency versions, or anything a reader gets faster from the code.

Aim for 5-10 pages. Prefer editing a page to adding one; add a page only for a topic no existing page can hold.

## When a page changes

Change a page when the work alters **behaviour, architecture, setup, or a concept the wiki describes**. Bug fixes, refactors, renames, tests, styling and dependency bumps normally change nothing, and that is the expected outcome.

## Page format

```markdown
---
covers: [src/auth/**, src/middleware/session.ts]
verified: 2026-12-13T15:40:00Z
---
# Authentication
```

- `covers`: the files the page describes, as globs from the repository root. `*` stays within one folder, `**` crosses folders, and `{a,b}` is not supported. Keep it narrow: a page covering `src/**` is always flagged. Use `covers: []` for a page that describes no code.
- `verified`: when the page was last checked and found correct **without** needing an edit. Only `--bump` writes it. Leave it out of new pages.
- `index.md` lists every page with a one-line summary. Update it when a page is added, renamed or removed.
- Keep no `log.md`: every branch appends to it, so it causes merge conflicts, and git history already records the same thing.

## Who does what

| Who | Job |
|---|---|
| Solene | Proposes the page structure; writes `wiki/index.md` and `wiki/AGENTS.md` when a wiki is created; fills **Documentation Impact** in tickets |
| Deyvin | Writes and updates pages; keeps `index.md` current; checks docs in reviews; fixes drift |
| Orchid | Routes documentation requests |

Only Deyvin writes content pages, because they must describe the code as built rather than as designed.

## Drift check

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/maintain-wiki/wiki_drift.py"
```

The resolved path changes with each plugin version, so never write it into a project file.

It flags a page when a file it covers changed after the page did, including uncommitted changes. Exit code 0 means clean, 1 means pages need attention, 2 means it could not run. It finds **suspects only**: read the page and the code before deciding. It cannot see wrong claims in a page whose code did not change.

| State | Meaning | Action |
|---|---|---|
| `STALE` | Covered code changed later than the page | Compare the page with the code |
| `BROKEN COVERS` | A glob matches no file, so code moved or was deleted | Fix `covers`, then recheck the page's claims |
| `NO COVERS` | Frontmatter is missing `covers` | Add it |
| `NOT TRACKED` | The page is ignored by git | Tell the user |

## Workflows

### Updating pages as part of a change

1. Run the drift check before editing a page. Editing resets the page's baseline, so if it is already flagged for earlier commits, check the whole page rather than only your part.
2. After the code works, update the affected pages from the actual code, not from the spec.
3. Run the check again. For each page flagged because of your change, read it: fix it if it is now wrong, otherwise leave it alone. **Do not bump here**, as that adds noise and merge conflicts to every PR.
4. Commit the pages in the same branch and PR as the code.

### Auditing the wiki

1. Run the drift check and go through every flagged page.
2. Wrong or outdated: fix it. Still correct: mark it with `--bump wiki/<page>.md`.
3. Check that `index.md` matches the pages and that links between pages resolve.
4. Report what was fixed, what was bumped, and what needs the user's knowledge.

Never bump a page you did not compare with the code.
