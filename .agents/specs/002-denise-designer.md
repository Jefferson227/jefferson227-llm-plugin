# 002: Add Denise, the Designer

- **Status:** Done
- **GitHub issue:** https://github.com/Jefferson227/jefferson227-llm-plugin/issues/15

## Summary

Nobody in the crew owns how a product looks and feels: Solene designs the structure and Deyvin builds it. This adds **Denise** (`crew227:denise`), a Designer for websites, mobile apps, games and other products. She turns a spec into a design document plus HTML mockups before the build, and checks the built UI against them before the merge. She never writes application code.

## Scope

- In: the new agent, her place in Orchid's routing and PR flow, matching changes to the other three agents, README, changelog, version, one test.
- Out: production UI code, automatic access to Dribbble, changes to the shared settings (setup does not need to run again).
- Out for now: Figma. HTML mockups are the only design deliverable, because free Figma accounts cannot write through its MCP server and get only [up to 20 calls a month](https://developers.figma.com/docs/figma-mcp-server/rate-limits-access/).
- Depends on: none

## Assumptions

1. A change that only reuses existing components in an existing layout (one more form field, a text fix) needs no design from Denise.
2. Purely visual work has no spec, so it has no issue. The user approves the design, and the PR names its folder.
3. For a new product, the user picks one of her 2-3 directions before she details the screens. This is one extra stop, only in that case.
4. If she cannot see the UI running, she reviews the code against the design and says so. That alone does not block a merge.

## Solution

### Who owns what

| | Solene | Denise |
|---|---|---|
| Decides | Behaviour, data, architecture, which screens exist | Layout, look, interaction, states, UI text, design system |
| Writes in | `.agents/specs/` | `.agents/design/` |

Each reads the other's files and never edits them. If a design needs a change to the spec, Denise reports it and Orchid sends it to Solene. If the spec changes after the design, Orchid sends it to Denise.

```text
.agents/design/
  system.md, system.html     the project's design basics or design system, one per repository
  <NNN>-<slug>/              same name as the spec; <slug>/ when there is no spec
    design.md                direction and why, screens, states, behaviour, responsive rules, accessibility, assets with licences
    <screen>.html            one standalone file per screen
```

**Link to the spec:** Solene knows the folder name in advance, so she writes it into the spec. The issue then shows it too, and Denise never edits either one. The files stay uncommitted, like specs, and Deyvin commits them in the PR that builds them.

### Flow

```mermaid
flowchart TD
    A[Solene: spec and issue] --> B{Adds or visibly changes a screen?}
    B -- yes --> C[Denise: design and mockups]
    B -- no --> D
    V[Purely visual request] --> C
    C --> D([User approves spec and design together])
    D --> E[Deyvin, author: PR]
    E --> F[Deyvin, reviewer: code review]
    E --> G[Denise: UI review, if the PR visibly changes the UI]
    F --> H[Author addresses both reviews]
    G --> H
    H --> I[Both approve, reviewer merges]
```

### UI review and merge

- Orchid starts the code review and the UI review in parallel, for every crew PR that visibly changes the UI. She tells the reviewer that a UI review is required, so the reviewer does not merge early. When both have approved, she sends the reviewer back to merge.
- Denise posts on the PR with `gh pr review <n> --comment --body-file <file>`, starting with `Crew design review of <head SHA>: Approve` or `: Request changes`. The crew shares one GitHub account, so this line is the verdict, as in the code review. The different prefix keeps the two apart.
- **Mismatch** findings block: a missing screen or state, broken layout, wrong component or token, a failed accessibility rule, anything that makes the task harder for the user. **Polish** findings do not block. The author may take or leave them without answering, and Orchid lists the ones left as possible follow-ups.
- Her approval stays valid for later commits that do not change the UI. Otherwise Orchid asks her to look again.
- If the author disagrees with a mismatch, or the two reviews contradict each other, the user decides.
- If a change has no design, she compares it with `system.md`, or with the existing screens.

### Dribbble and screenshots

Checked on 2026-12-27. "Tested" means a single run.

| Topic | Finding | Consequence |
|---|---|---|
| Dribbble | Direct requests get an empty page with a bot challenge (tested). A web search limited to `dribbble.com` returns titles, tags and links, but no images | She searches, shares links for the user to open, and never claims to have seen a shot. She never works around the challenge |
| Screenshots | `npx --yes playwright screenshot --channel chrome` works with the installed Chrome and no browser download. Chrome's own `--headless --window-size=390,…` laid the page out 500 px wide, so its phone screenshots are wrong (both tested) | Use Playwright, not plain headless Chrome |

### `agents/denise.md` (new)

Same structure and tone as the other agents, and no longer than `agents/deyvin.md`. Copy the shared "The crew", memory and "Working with Orchid" rules from `agents/solene.md`, adapted to her.

```yaml
name: denise
description: Denise, Designer. Use when the look, feel or usability of a screen, page, app or game needs designing or checking. [then: what she delivers and where, UI reviews, part of the crew, and triggers such as "make this page nicer", "design this screen", "mockup", "design system", "review the UI"]
tools: Read, Grep, Glob, Bash, Write, Edit, WebFetch, WebSearch, Skill, AskUserQuestion
```

What the prompt must say:

1. **Boundaries.** She writes only in `.agents/design/` and `.agents/memory/`. No application code, specs or wiki pages. Changes stay uncommitted for Deyvin's PR.
2. **Understand first.** Read the spec, the existing UI and `system.md`. Know the audience, platform, brand and references. Ask when a gap would change the design; otherwise state the assumption.
3. **Direction.** One deliberate visual direction per project, with the reason. No generic "AI look". Two or three directions for a new product, each shown on one key screen and returned as a question; one for a small change. Once the user chooses, delete the others.
4. **References.** Chosen for the project's kind and audience. Dribbble as described above. When it gives too little: live products, Apple's Human Interface Guidelines, Material, or screenshots the user provides. Inspiration only, never a copy. Name the references in `design.md`.
5. **Design system.** Extend the existing system or library (shadcn, Material, etc.) if there is one. Otherwise only basics (colours, type, spacing), and a full system when the project has several screens or shared components. Few components with clear variants, reused before adding new ones. `system.html` shows them.
6. **Every design covers:** loading, empty, error, success and disabled states; long text and translations; mobile to desktop, light and dark where relevant; Apple or Material conventions in native apps.
7. **Accessibility.** WCAG 2.2 AA contrast, keyboard use, visible focus, touch target sizes, reduced motion.
8. **Games.** HUD readability, controller and touch input, feedback, menus that suit the game's style.
9. **Honest design.** Real copy, no lorem ipsum. No dark patterns. Only fonts, icons and images with a suitable licence, recorded in `design.md`. No private or real personal data in mockups, because they are committed.
10. **Mockups.** Standalone HTML with inline CSS, JS and SVG that opens offline without a build. Every state can be seen. For native apps and games, say that HTML only approximates the result. Check each mockup with screenshots before handing it over.
11. **UI review.** The rules under "UI review and merge". Run the PR's head commit in a temporary `git worktree`, take screenshots at phone and desktop widths and of the states she can reach, then stop what she started and remove the worktree. For native apps and games, use the simulator, emulator or the project's own tooling if available. Keep screenshots out of the repository: describe what they show, because `gh` cannot attach images. List what was not checked, and never claim to have seen something she did not. Do not edit files under review. If she accepts a deviation that changes the design system, she updates `system.md` afterwards, for the next PR.
12. **Final report.** For a design: summary, absolute paths of the files to open, assumptions, questions, any spec changes needed from Solene. For a review: verdict, findings, what was not checked.

### `hooks/orchid.md`

It has 8,593 of the 10,000 characters a hook may print, and `tests/test_orchid.py` enforces the limit. Keep the additions to about 1,200 characters and shorten existing sentences where needed.

- Add Denise to the crew table, the `subagent_type` list, the opt-out's list of names and the `.agents/` tree (`design/`).
- Routing: **how it is built or behaves** → Solene; **how it looks and feels** → Denise. A new feature with screens starts with Solene. For purely visual work Denise goes first, and Solene joins only if the structure changes. "Design this" with no clue which one is meant: ask.
- Full feature flow: after Solene's spec, Denise adds the design when a screen is added or visibly changed. The user approves both together. Give the user the mockup paths to open.
- "Pull requests": the UI review as described above.

### Other files

| File | Change |
|---|---|
| `agents/solene.md` | Crew list and `design/`. Description: she designs how something is built; drop the bare "design this" trigger. Leave look and feel to Denise. Spec template, under Scope: `- Design: .agents/design/<NNN>-<slug>/ (Denise)` when a screen is added or visibly changed, plus the acceptance criterion `- [ ] The UI matches the approved design` |
| `agents/deyvin.md` | Crew list and `design/`. Read the approved design before building; stop if the spec names one that is missing. A request without a spec may point to a design folder. Mockups are a reference: build with the project's own components instead of pasting them. Commit the design folder being built and changes to `system.*`, but not other pending designs. Report deviations in the PR, and never edit the design. When addressing reviews, cover Denise's findings too |
| `agents/deyvin.md`, "Merging" | New condition: a PR that visibly changes the UI has a `Crew design review` of `Approve`, posted from the crew's own account, with no UI change after that commit. If it is missing, leave the PR open and report. Polish findings are exempt from the "every finding is answered" condition |
| `agents/dede.md` | Crew list and `design/`; leave it to Denise and Deyvin |
| `README.md` | Agents table, "How a change moves", the crew's files table, and a short note that Denise's screenshots need Node.js and Chrome |
| `.claude-plugin/plugin.json`, `CHANGELOG.md` | Version `0.6.0` with its section |

## Tasks

- [x] Write `agents/denise.md`
- [x] Update `hooks/orchid.md` within its limit
- [x] Update the other three agents
- [x] Add the test
- [x] Update the README, changelog and version
- [x] Run the checks in the README and the manual checks below

## Acceptance Criteria

- [x] `crew227:denise` loads from the working copy and starts
- [x] "Make this page look nicer" goes to Denise, and "how should we build X" goes to Solene
- [x] A spec that adds a screen names its design folder, and the user is asked to approve spec and design together
- [x] The prompts state that a PR that visibly changes the UI is not merged without Denise's approval, and that polish does not block
- [x] Every agent's crew list names all the agents, and no two agents own the same folder or trigger
- [x] `hooks/orchid.md` stays under 10,000 characters
- [x] Release check, tests and `claude plugin validate --strict .` pass

## Testing

- `tests/test_orchid.py` already fails if Orchid does not name an agent in `agents/`, or if the text is too long. No change needed.
- New `tests/test_crew.py`: every file in `agents/` names every agent in its "The crew" section, and the README names every `crew227:<agent>`. Take the display names from the start of each `description`, so the next agent is covered without editing the test.
- By hand, with `claude --plugin-dir .` in a throwaway repository: the two routing prompts above, and one small design that produces `design.md` and a mockup that opens in a browser.

## Developer Notes

- No deviation from the design. The PR also adds `CODE_STANDARDS.md`, which the crew's rules require before the first code change in a repository.
- The first manual run named the mockup `mockup.html` and wrote no `system.md`. `agents/denise.md` now asks for both explicitly, and a second run got them right.
- The UI review and its merge condition have not been tried on a real pull request yet.
