# 001-04: Setup script for settings and status line

- **Spec:** [001 crew227 plugin for Claude Code](../specs/001-crew227-plugin.md)
- **Type:** Feature
- **Priority:** High
- **Estimate:** M
- **Depends on:** 001-01
- **Status:** In Progress
- **GitHub issue:** https://github.com/Jefferson227/jefferson227-llm-plugin/issues/4

## Summary
A plugin cannot apply user settings such as the model, effort level or main status line. Add a script, run once per machine, that merges the shared settings into `~/.claude/settings.json` and installs the status line script, with a backup first.

## Scope
- In scope: `machine/settings.json`, `machine/statusline-command.sh`, `scripts/setup.py`, README section.
- Out of scope: installing the plugin, moving the original agents or `CLAUDE.md`, `settings.local.json`, a Windows status line.

## Implementation Notes
- Contract, merge rules and exit codes: spec section 7.3. Keys to include: spec section 7.2. Edge cases: spec section 7.5.
- `machine/statusline-command.sh`: copy of `~/.claude/statusline-command.sh`, with a generic folder name in the header's example line.
- `statusLine.command` is `bash ~/.claude/statusline-command.sh`.
- `scripts/setup.py`: Python standard library only, 3.9 or later. Find `machine/` relative to the script, not to the current directory.
- Order: read and merge everything, stop on any error, back up, copy the status line script, then write the settings.
- Backups sit next to the original as `<name>.crew227-<YYYYMMDD-HHMMSS>.bak`. Back up only files that will change.
- Keep the existing file's permissions.
- README: run setup from a normal terminal after installing the plugin, try `--dry-run` first, how to restore a backup, and that setup must be run again when the changelog says the shared settings changed.
- Bump the version and add the changelog section.

## Acceptance Criteria
- [ ] On an empty config directory, setup creates both files and the status line shows in a session
- [ ] Existing keys that the repository does not mention are unchanged
- [ ] A changed file has a timestamped backup identical to the original
- [ ] A second run reports nothing to do and writes nothing, including no backup
- [ ] `--dry-run` shows the same changes and writes nothing
- [ ] An invalid `settings.json` gives exit code 1 and leaves every file untouched
- [ ] The output shows only keys that change
- [ ] No absolute home path in the shipped files

## Testing
Unit tests with a temporary `CLAUDE_CONFIG_DIR`: no existing files, unrelated keys kept, nested merge of `modelSettings` and `extraKnownMarketplaces`, conflict won by the repository, second run, dry run, invalid JSON, symlinked `settings.json`, and a config directory with a space in its path.
