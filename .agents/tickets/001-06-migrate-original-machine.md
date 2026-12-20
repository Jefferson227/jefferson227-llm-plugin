# 001-06: Migrate the original machine

- **Spec:** [001 crew227 plugin for Claude Code](../specs/001-crew227-plugin.md)
- **Type:** Chore
- **Priority:** Medium
- **Estimate:** S
- **Depends on:** 001-02, 001-03, 001-04
- **Status:** Done
- **GitHub issue:** https://github.com/Jefferson227/jefferson227-llm-plugin/issues/6

## Summary
The machine that holds the originals would load everything twice once the plugin is installed: agents listed twice and Orchid's instructions loaded twice. Move the originals to a backup, only with the user's explicit approval.

## Scope
- In scope: installing the plugin on that machine, running setup, moving the originals listed below.
- Out of scope: deleting anything, other skills, `settings.local.json`, other machines.

## Implementation Notes
1. Install from GitHub with the README commands. Run `setup.py --dry-run`, show the result to the user, then run it.
2. Compare the originals with the plugin files. Any difference beyond those listed in 001-02 and 001-03 is a later edit: stop, and bring it into the plugin with a PR first.
3. Check in a new session that the three `crew227:` agents and both skills are listed.
4. **Show the user the exact list of moves and wait for approval.** Approval of this ticket or the spec does not count.
5. Move these, keeping their relative paths, into `~/.claude/crew227-migration-<YYYYMMDD-HHMMSS>/`:
   - `~/.claude/agents/dede.md`, `deyvin.md`, `solene.md`
   - `~/.claude/skills/maintain-wiki/`, `create-llm-wiki/`
   - `~/.claude/CLAUDE.md`, only if it still holds nothing but the Orchid instructions. Otherwise, remove just that part and keep a full copy in the backup.
6. Restart Claude Code and check the acceptance criteria. If one fails, move the files back.

The user decides when to delete the backup. There is no PR; the ticket's status change goes in with the next PR.

## Acceptance Criteria
- [x] The user approved the list of moves before anything was moved
- [x] Each crew agent and each of the two skills is listed once, under `crew227:`
- [x] A new session answers as Orchid, and `[no-agent]` is answered as plain Claude
- [x] The status line and settings work as before
- [x] Other skills in `~/.claude/skills` are untouched
- [x] The backup holds every moved file, and the user has the restore command

## Testing
Manual, as in the acceptance criteria.

## Implementation Notes (Developer)
- The migration was done on 2026-12-20. Nothing was deleted: the originals are in a backup folder in `~/.claude`.
- After restarting, the user confirmed that Orchid answers from the plugin's `SessionStart` hook, that the status line works, and that everything seems to be working as expected.
- `[no-agent]` and the single `crew227:` listing were checked in headless sessions, not in an interactive one.
- **Approval of the moves:** the user was shown the full list of moves and changes, and approved it before anything was touched.
- **Other skills:** a listing from 2026-12-18, before the migration, matches the current one, with none missing or added. None of their files has changed since 2026-12-19.
- **Backup:** it holds all 7 moved files, plus copies of the 2 files that setup changes. The restore commands are given to the user along with this PR.
- Auto-update has not been shown to work yet. The user updated to 0.4.1 by hand, less than ten minutes after #12 was merged.
