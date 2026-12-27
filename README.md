# jefferson227-llm-plugin

The `crew227` plugin for Claude Code: my agents, skills and settings, shared across machines.

The design and the work planned are in [`.agents/`](.agents/specs/001-crew227-plugin.md). Changes are listed in the [changelog](CHANGELOG.md).

## What is inside

Claude Code puts the plugin name in front of every agent and skill.

| Agent | Role |
|---|---|
| `crew227:solene` | Solution Architect: designs, writes specs, publishes each one as a GitHub issue |
| `crew227:denise` | Designer: designs how screens look and feel, as HTML mockups, and reviews the built UI |
| `crew227:deyvin` | Developer: implements each spec in one pull request, reviews code, merges reviewed pull requests, writes wiki pages |
| `crew227:dede` | DevOps Engineer: deploys `main` and manages the cloud service |

| Skill | Purpose |
|---|---|
| `crew227:maintain-wiki` | Keeps a repository's `wiki/` true to the code, with a drift check |
| `crew227:create-llm-wiki` | Proposes and builds a `wiki/` for a repository that has none |

### Orchid

A `SessionStart` hook adds the Orchid instructions ([`hooks/orchid.md`](hooks/orchid.md)) to every session. Orchid reads each request, hands it to the right agent and reports back.

Put `[no-agent]` anywhere in a prompt to have plain Claude answer it. The next prompt without the tag goes to Orchid again.

### How a change moves

One spec is one GitHub issue and one pull request.

1. Solene writes the spec and publishes it as an issue. If it adds or visibly changes a screen, Denise adds a design with mockups you can open in a browser. You approve both together. For purely visual work there is only a design.
2. Deyvin implements it on a branch from `main` and opens the pull request.
3. A second Deyvin, who did not write the code, reviews it on GitHub. The author addresses every finding. If the change is visible in the UI, Denise also compares it with the design. A mismatch must be resolved; polish is optional.
4. The reviewer merges when nothing is left open, Denise has approved any UI change, and the tests pass.
5. Dedé deploys, once you approve. Where merging to `main` deploys by itself, the merge is the deploy. You are asked first only if it would do something destructive or irreversible, such as a migration that drops data.

To be asked before every merge or deployment, say so. A standing request is saved in `.agents/memory/`. You are also asked when a repository rule needs a human, or when author and reviewer disagree.

The crew keeps its files in the repository it works on:

| File | Content |
|---|---|
| `CODE_STANDARDS.md` | Standards for each language, written before the first code change and based on the existing code |
| `.agents/specs/` | The specs |
| `.agents/design/` | The design system, and a design document and mockups for each change to the UI |
| `.agents/memory/` | Short notes shared by all agents across sessions |
| `.agents/devops/` | Deployment profile and log |

## Install

Needs macOS or Linux, `git`, `python3` (3.9 or later) and [Claude Code](https://code.claude.com/docs).

Denise takes screenshots with Playwright, which also needs Node.js and Chrome. Without them she still designs, and reviews the UI from the code.

```bash
claude plugin marketplace add Jefferson227/jefferson227-llm-plugin
claude plugin install crew227@jefferson227
```

Then apply the [shared settings](machine/settings.json) and the status line, which a plugin cannot do by itself. Run this from a normal terminal, and look at the dry run first:

```bash
python3 ~/.claude/plugins/marketplaces/jefferson227/scripts/setup.py --dry-run
python3 ~/.claude/plugins/marketplaces/jefferson227/scripts/setup.py
```

Restart Claude Code afterwards.

Setup merges the shared settings into `~/.claude/settings.json` and copies the status line script to `~/.claude/statusline-command.sh`. Shared values win over the machine's values, and other settings stay as they are. The shared settings also [turn off the attribution lines and session links](https://code.claude.com/docs/en/settings-reference#attribution) that Claude Code adds to commits and pull requests, in every session on the machine. The status line also needs `jq`.

If you use `CLAUDE_CONFIG_DIR`, setup changes that directory instead, and the commands above start with it in place of `~/.claude`.

### Undo setup

Setup backs up every file it changes, next to the original, and prints the commands that restore them. For example:

```bash
cp ~/.claude/settings.json.crew227-<YYYYMMDD-HHMMSS>.bak ~/.claude/settings.json
```

## Update

Setup turns on auto-update for this marketplace, but a merged change does not arrive immediately. In an interactive session, Claude Code [checks for updates](https://code.claude.com/docs/en/plugins/loading#when-auto-update-runs) after your first message, following a random delay of up to ten minutes. The new version then loads with `/reload-plugins` or the next time Claude Code starts.

So send a message, keep the session open for more than ten minutes, then restart. To update right away instead, run these commands and restart:

```bash
claude plugin marketplace update jefferson227
claude plugin update crew227@jefferson227
```

Run setup again when the changelog says that the shared settings or the status line changed.

## Changing this repository

`main` only accepts pull requests, one per change. For each change:

1. Create a branch from up-to-date `main`, never from another pull request's branch.
2. Raise `version` in `.claude-plugin/plugin.json`, the only place it is set:
   - **major** for a breaking change, such as a renamed agent
   - **minor** for a new or changed component
   - **patch** for fixes, documentation and CI
3. Add a section for that version at the top of `CHANGELOG.md`. Say so when setup must be run again:

   ```markdown
   ## [0.2.0] - 2026-12-20
   ### Added
   - What changed, in one line.
   ```

4. Try the plugin from the working copy:

   ```bash
   claude --plugin-dir .
   ```

5. Run the checks that GitHub Actions runs on the pull request:

   ```bash
   python3 scripts/check_release.py --base origin/main
   python3 -m unittest discover -s tests
   claude plugin validate --strict .
   ```

6. Open the pull request. It is merged after a review with every concern addressed and the tests passing. GitHub only allows the merge when `release-check` passes and the branch is up to date with `main`. `validate` is advisory, because a new Claude Code release could break it.

### Keep private data out

This repository is public, and so are its issues and pull requests. Never add email addresses, tokens, absolute home paths or the names of private projects.

In a fresh clone, set the GitHub noreply address before the first commit. It is shown under **Settings > Emails** on GitHub.

```bash
git config user.email "<id>+<username>@users.noreply.github.com"
```
