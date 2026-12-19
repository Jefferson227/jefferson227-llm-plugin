# 001-03: Load the Orchid instructions with a SessionStart hook

- **Spec:** [001 crew227 plugin for Claude Code](../specs/001-crew227-plugin.md)
- **Type:** Feature
- **Priority:** High
- **Estimate:** S
- **Depends on:** 001-02
- **Status:** In Progress
- **GitHub issue:** https://github.com/Jefferson227/jefferson227-llm-plugin/issues/3

## Summary
Plugins do not load a `CLAUDE.md`, so the Orchid instructions need another way into the session. A `SessionStart` hook prints them from a Markdown file, and Claude Code adds that output to the main session's context.

## Scope
- In scope: `hooks/hooks.json`, `hooks/orchid.md`, the wording changes below.
- Out of scope: changing Orchid's routing rules; removing `~/.claude/CLAUDE.md` (001-06).

## Implementation Notes
- `hooks/hooks.json`: one `SessionStart` command hook, no matcher, `timeout` 10, with the command `cat "${CLAUDE_PLUGIN_ROOT}/hooks/orchid.md"`. Keep the quotes around the path.
- `hooks/orchid.md`: copy of `~/.claude/CLAUDE.md` with these changes only:
  - Lines 17-19 and 26: `solene`, `deyvin` and `dede` become `crew227:solene`, `crew227:deyvin` and `crew227:dede`. Bare names fail with "Agent type not found".
  - Line 56: the skill path becomes the `crew227:maintain-wiki` skill. Hook output gets no path substitution, so the file must contain no plugin paths.
  - The opt-out section: "this whole file's Orchid persona and routing rules" becomes "these Orchid instructions, persona and routing rules included", because the reader no longer sees a file.
- Hook output is capped at 10,000 characters. The text is about 5,300.
- Bump the version, add the changelog section, and mention Orchid and `[no-agent]` in the README.

## Acceptance Criteria
Checked with `claude --plugin-dir . --setting-sources project`, so the original `CLAUDE.md` is not loaded:
- [ ] Asked who it is, the session answers as Orchid
- [ ] A request to a crew member starts the matching `crew227:` agent
- [ ] The same question with `[no-agent]` is answered as plain Claude, and the next prompt without the tag is answered as Orchid
- [ ] Orchid is still active after `/clear` and after `/compact`
- [ ] A crew agent reports no instruction telling it to be Orchid

## Testing
Unit tests: `hooks/orchid.md` is below 10,000 characters, contains `[no-agent]`, contains no `${`, and every `crew227:<name>` in it matches an agent or skill in the repository. The manual checks go in the PR description.
