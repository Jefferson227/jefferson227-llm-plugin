# 001-02: Port the agents and their skills

- **Spec:** [001 crew227 plugin for Claude Code](../specs/001-crew227-plugin.md)
- **Type:** Feature
- **Priority:** High
- **Estimate:** M
- **Depends on:** 001-01
- **Status:** In Progress
- **GitHub issue:** https://github.com/Jefferson227/jefferson227-llm-plugin/issues/2

## Summary
Add the three agents and the two skills they use to the plugin. Replace the hardcoded `~/.claude/skills/...` paths, which do not exist on a machine that only has the plugin.

## Scope
- In scope: `agents/`, `skills/`, the reference changes below.
- Out of scope: any other change to what the agents do; other skills; editing the originals in `~/.claude`.

## Implementation Notes
Copy the files from `~/.claude`, then change only this:

| File | Change |
|---|---|
| `agents/deyvin.md`, `agents/solene.md` line 4 | Add `Skill` to `tools` |
| `agents/deyvin.md` lines 60 and 122, `agents/solene.md` line 160 | Refer to the `crew227:maintain-wiki` skill and say to load it with the `Skill` tool |
| `agents/solene.md` line 164 | Same, for `crew227:create-llm-wiki` |
| `agents/deyvin.md` line 104 | `python3 "${CLAUDE_PLUGIN_ROOT}/skills/maintain-wiki/wiki_drift.py"` |
| `skills/maintain-wiki/SKILL.md` line 60, `skills/create-llm-wiki/SKILL.md` line 103 | Same command as above |
| `skills/create-llm-wiki/SKILL.md` lines 100, 125 and 138 | Name the skill `crew227:maintain-wiki` |
| `skills/maintain-wiki/SKILL.md`, after the command | Add: the resolved path changes with each plugin version, so never write it into a project file |

- Agents must load the skills with `Skill`, not `Read`. `Read` returns the raw file with `${CLAUDE_PLUGIN_ROOT}` unresolved, and that variable is not set in Bash commands.
- `agents/dede.md` and `wiki_drift.py` are copied unchanged. Keep the script executable.
- Bump the version, add the changelog section, and list the agents and skills in the README.

## Acceptance Criteria
- [ ] `claude plugin details crew227` lists three agents and two skills
- [ ] Compared with the originals, only the changes in the table appear
- [ ] With `claude --plugin-dir . --setting-sources project`, `crew227:deyvin` loads `crew227:maintain-wiki` and quotes a drift command with an absolute path that exists
- [ ] That command runs in a repository with a `wiki/` folder
- [ ] No shipped file contains `~/.claude/skills/`, `~/.claude/agents/` or an absolute home path

## Testing
Unit test that scans `agents/`, `skills/`, `hooks/`, `machine/` and `scripts/` for the forbidden paths, skipping folders that do not exist yet. The manual checks above go in the PR description.
