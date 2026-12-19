# 001: crew227 plugin for Claude Code

- **Status:** Approved
- **Author:** Solene (Solution Architect)
- **Date:** 2026-12-18
- **Related tickets:** 001-01, 001-02, 001-03, 001-04, 001-05, 001-06

## 1. Context & Problem

The owner's Claude Code setup (three agents, the skills they use, the Orchid orchestrator instructions, settings and a status line) lives in `~/.claude` on one machine. Nothing carries it to other machines, and changes to it are not versioned.

This repository packages that setup as a Claude Code plugin named `crew227`.

Decisions already made by the owner:

| Topic | Decision |
|---|---|
| Visibility | Public repository |
| Plugin name | `crew227`, so components are named `crew227:solene` and so on |
| Changes to `main` | Only through a PR. Enforced by the active ruleset "main: PR only" (no bypass, 0 approvals) |
| Every PR | Adds a `CHANGELOG.md` section and bumps `version` in `plugin.json`. A GitHub Actions check flags PRs missing either |
| First version | Three agents, the skills they use, the Orchid instructions through a `SessionStart` hook, and settings plus status line through a setup script run once per machine |

## 2. Goals

- Install the crew on a new machine with a few documented commands.
- Deliver later changes through a normal plugin update.
- Apply the shared settings and status line without losing what a machine already has.
- Keep the `[no-agent]` opt-out working.
- Keep private data out of this public repository.

## 3. Non-goals

- Other personal skills, machine-local settings (`settings.local.json`), permissions, MCP servers, credentials.
- Syncing from a machine back to the repository. The repository is the source of truth, and changes arrive by PR.
- A PowerShell status line, or testing on Windows.
- Submission to Anthropic's plugin directory.
- Automatic removal of the original files in `~/.claude`.

## 4. Assumptions

- Target machines run macOS or Linux with `git`, `python3` (3.9 or later) and Claude Code. `jq` is needed by the status line only.
- On a conflict, the repository's value wins over the machine's value. The goal is identical settings, and the backup makes it reversible.
- `.agents/` is committed. The spec and tickets go in with the first PR.

## 5. Current State

The repository holds only `README.md`, whose title still has the old name (`README.md:1`).

Sources to port, all under `~/.claude`:

| Source | Needs changing |
|---|---|
| `agents/dede.md` | Nothing |
| `agents/deyvin.md` | Skill paths on lines 60, 104 and 122; `tools` on line 4 |
| `agents/solene.md` | Skill paths on lines 160 and 164; `tools` on line 4 |
| `skills/maintain-wiki/` | Script path in `SKILL.md:60`; `wiki_drift.py` is unchanged |
| `skills/create-llm-wiki/SKILL.md` | Script path on line 103; skill names on lines 100, 125 and 138 |
| `CLAUDE.md` (Orchid) | Agent names on lines 17-19 and 26; skill path on line 56; the opt-out's "this whole file" wording |
| `settings.json` | Absolute home path in `statusLine.command` |
| `statusline-command.sh` | Nothing, apart from a generic example in the header comment |

### Verified behaviour

Checked on 2026-12-18 with Claude Code 2.1.353, using throwaway plugins outside this repository. Each was a single run.

| Question | Result |
|---|---|
| Does a bare `subagent_type` find a plugin agent? | **No.** It fails with "Agent type not found". Only `<plugin>:<agent>` works |
| Does plain stdout from a `SessionStart` hook reach the main session? | Yes |
| Does it reach subagents? | No. `~/.claude/CLAUDE.md` does reach them today |
| With the Orchid text supplied only by the hook, does the session act as Orchid? | Yes, and it named `crew227:dede` as the agent for a deploy |
| Does `[no-agent]` still switch Orchid off? | Yes |
| Is `${CLAUDE_PLUGIN_ROOT}` resolved in a skill that a subagent loads with the `Skill` tool? | Yes, when `Skill` is in the agent's `tools` |
| Does `claude plugin validate --strict` pass with both manifests at the repository root, and with an empty config directory? | Yes |

From the official documentation: hook output is capped at 10,000 characters, and longer output is replaced by a file path and a short preview. The Orchid text is about 5,300 characters.

## 6. Options Considered

### Loading the Orchid text

| Option | Pros | Cons |
|---|---|---|
| **A. Hook runs `cat` on a Markdown file (chosen)** | No code and nothing to parse | The text cannot contain plugin paths |
| B. Hook script that resolves paths and prints JSON | Can substitute paths | More code and another runtime dependency for one reference |

Option A works because the only path in the text can be replaced by a skill name, `crew227:maintain-wiki`.

### How agents reach the shared skills

| Option | Pros | Cons |
|---|---|---|
| **A. Add `Skill` to the agent's `tools` and refer to skills by name (chosen)** | Paths inside the skill are resolved; loaded only when needed | One extra tool for two agents |
| B. `Read` the file at `${CLAUDE_PLUGIN_ROOT}/skills/...` | No new tool | `Read` returns the raw file, so the variable inside it stays unresolved and the drift command breaks |
| C. Preload with the `skills` frontmatter field | Always available | Pays for the full skill on every run, though most repositories have no wiki |

### Where the status line script lives

| Option | Pros | Cons |
|---|---|---|
| **A. Setup copies it to `~/.claude/statusline-command.sh` (chosen)** | Stable path that survives plugin updates and removal | Setup must be run again when the script changes |
| B. Point the setting into the plugin directory | No copy | That path contains the version and changes on every update |

## 7. Proposed Solution

### 7.1 Architecture / Components

The repository root is both the marketplace and the plugin.

```text
.claude-plugin/
  plugin.json             name crew227, version (the only place it is set)
  marketplace.json        name jefferson227, one plugin with source "./"
agents/                   dede.md, deyvin.md, solene.md
skills/
  maintain-wiki/          SKILL.md, wiki_drift.py
  create-llm-wiki/        SKILL.md
hooks/
  hooks.json              SessionStart: cat orchid.md
  orchid.md               Orchid instructions
machine/
  settings.json           shared settings
  statusline-command.sh
scripts/
  setup.py                run once per machine
  check_release.py        run by CI on each PR
tests/                    unittest, standard library only
.github/workflows/pr.yml
CHANGELOG.md
README.md
```

Do not add a `CLAUDE.md` at the repository root. Claude Code does not load it from a plugin, and the validator warns about it.

### 7.2 Data Model

**`machine/settings.json`** holds these keys from the current settings: `model`, `effortLevel`, `modelSettings`, `tui`, `editorMode`, `agentPushNotifEnabled`, and `statusLine` with the command `bash ~/.claude/statusline-command.sh`. It also holds:

```json
{
  "extraKnownMarketplaces": {
    "jefferson227": {
      "source": { "source": "github", "repo": "Jefferson227/jefferson227-llm-plugin" },
      "autoUpdate": true
    }
  }
}
```

Auto-update is off by default for third-party marketplaces. Turning it on lets merged PRs reach every machine without a manual step (see Open Questions).

Left out: `enabledPlugins` (written by the install command) and third-party marketplaces.

**Versioning** is `MAJOR.MINOR.PATCH`: major for a breaking change such as a renamed agent, minor for a new or changed component, patch for fixes, documentation and CI. Versions start at `0.1.0`.

**`CHANGELOG.md`** has the newest version first:

```markdown
## [0.2.0] - 2026-12-20
### Added
- ...
```

### 7.3 Interfaces / API Contracts

**Install and update**

```bash
claude plugin marketplace add Jefferson227/jefferson227-llm-plugin
claude plugin install crew227@jefferson227
python3 ~/.claude/plugins/marketplaces/jefferson227/scripts/setup.py --dry-run
python3 ~/.claude/plugins/marketplaces/jefferson227/scripts/setup.py

claude plugin update crew227@jefferson227
```

Claude Code keeps its clone of the marketplace in `~/.claude/plugins/marketplaces/<name>/`. That path has no version in it, so the setup command stays the same across releases.

**`scripts/setup.py [--dry-run]`**

- Target directory: `$CLAUDE_CONFIG_DIR` if set, otherwise `~/.claude`. With `CLAUDE_CONFIG_DIR` set, `statusLine.command` uses that directory's absolute path, shell-quoted.
- Merge: objects merge recursively, any other value is replaced by the repository's, and keys the repository does not mention stay untouched.
- Output: each changed key with its old and new value, the files copied, the backup paths, and how to restore them. It never prints keys it does not change.
- Exit codes: `0` applied, nothing to do, or dry run finished; `1` could not run, nothing written.

**`scripts/check_release.py --base <git-ref>`** fails with a clear message unless:

1. `version` in `plugin.json` is `MAJOR.MINOR.PATCH` and higher than on the base. If the base has no `plugin.json`, any valid version passes.
2. The first version heading in `CHANGELOG.md` is `## [<that version>] - YYYY-MM-DD`, with at least one entry below it.
3. The entry in `marketplace.json` sets no `version`, so there is one source of truth.

**`.github/workflows/pr.yml`** runs on `pull_request` with `permissions: contents: read`:

- `release-check`: runs `check_release.py` against the base branch.
- `validate`: runs the unit tests and `claude plugin validate --strict .`

### 7.4 Flow

```mermaid
sequenceDiagram
    participant U as User
    participant CC as Claude Code
    participant H as SessionStart hook
    participant A as crew227 agent
    U->>CC: start session
    CC->>H: run cat orchid.md
    H-->>CC: Orchid instructions (main session only)
    U->>CC: "implement ticket X"
    CC->>A: Agent(subagent_type "crew227:deyvin")
    A->>A: Skill("crew227:maintain-wiki") if the repo has wiki/
    A-->>CC: report
    U->>CC: "[no-agent] ..."
    CC-->>U: answers as plain Claude
```

### 7.5 Error Handling & Edge Cases

- **Hook:** no matcher, so it runs on startup, resume, clear, compact and fork. Compaction can drop the text, so it must be added again. If the hook fails, the session continues without Orchid.
- **First session after install:** a prompt sent before the plugin finishes loading may miss the hook text. Restarting fixes it.
- **Setup, invalid `settings.json`:** stop before writing anything.
- **Setup, second run:** no changes means no writes and no new backup.
- **Setup, interrupted:** each file is written to a temporary file and then swapped in. If `settings.json` is a symlink, its target is updated and the link stays.
- **Setup, `jq` missing:** warn and continue.
- **Versioned paths:** `${CLAUDE_PLUGIN_ROOT}` resolves to a path that changes with each version. Agents must not copy it into files they write, such as a project's `wiki/AGENTS.md`.
- **Two open PRs with the same version:** solved by requiring branches to be up to date (ticket 001-05).

### 7.6 Security & Privacy

- The repository, its issues and its PRs are public. Nothing in them may contain email addresses, tokens, absolute home paths, or private project names.
- A unit test fails if a shipped file contains an absolute home path or a `~/.claude/skills/` or `~/.claude/agents/` path.
- Commits use the GitHub noreply address in the repository's local git config. A fresh clone does not inherit it, so the README says to set it.
- The workflow uses `pull_request`, not `pull_request_target`, with a read-only token and no secrets.
- With auto-update on, whatever reaches `main` runs on every machine. The PR rule is what protects that.

### 7.7 Observability

Not applicable beyond `claude plugin list`, `claude plugin details crew227`, and the setup script's output.

## 8. Migration & Rollout

Tickets 001-01 to 001-04 each ship one PR. Ticket 001-05 changes the GitHub ruleset.

Ticket 001-06 migrates the machine that holds the originals. Until then both copies load: agents appear twice and the Orchid text loads twice. This is safe because the plugin text uses `crew227:` names. During that time, change agents only in this repository.

The migration needs the owner's explicit approval when it runs. It moves the originals to a backup directory and deletes nothing. Rollback is moving them back.

## 9. Testing Strategy

- **Unit tests** (`python3 -m unittest`): release check, setup script against a temporary `CLAUDE_CONFIG_DIR`, shipped-file path scan, Orchid text below 10,000 characters.
- **Validation:** `claude plugin validate --strict .`
- **Manual checks before each PR:** `claude --plugin-dir .`, as listed in each ticket. Add `--setting-sources project` to leave out the originals in `~/.claude`.

## 10. Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Hook context may carry less weight than `CLAUDE.md` | It worked in the checks above. Repeat them in 001-03 |
| A Claude Code release changes plugin validation and breaks CI | Only `release-check` becomes required; `validate` stays advisory |
| The originals change between porting and migration | 001-06 compares them with the plugin before moving anything |
| Setup replaces a value a machine needs | Dry run, backup, and a printed restore command |

## 11. Open Questions

1. **Auto-update:** should setup turn it on for this marketplace? Recommended: yes. The design assumes yes.
2. **License:** a public repository without a license gives others no right to reuse it. Recommended: add none for now. It can be added in any later PR.

## 12. Ticket Breakdown

| Order | Ticket | Depends on | Version |
|---|---|---|---|
| 1 | 001-01 Plugin skeleton and release check | none | 0.1.0 |
| 2 | 001-02 Port the agents and their skills | 001-01 | 0.2.0 |
| 3 | 001-03 Load the Orchid instructions with a SessionStart hook | 001-02 | 0.3.0 |
| 4 | 001-04 Setup script for settings and status line | 001-01 | 0.4.0 |
| 5 | 001-05 Make the release check required | 001-01 | no PR |
| 6 | 001-06 Migrate the original machine | 001-02, 001-03, 001-04 | no PR |

Versions assume this order; take the next free one if it changes.
