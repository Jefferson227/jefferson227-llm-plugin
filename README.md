# jefferson227-llm-plugin

The `crew227` plugin for Claude Code: my agents, skills and settings, shared across machines.

The design and the work planned are in [`.agents/`](.agents/specs/001-crew227-plugin.md). Changes are listed in the [changelog](CHANGELOG.md).

## What is inside

Claude Code puts the plugin name in front of every agent and skill.

| Agent | Role |
|---|---|
| `crew227:solene` | Solution Architect: designs, writes specs and tickets, publishes tickets as GitHub issues |
| `crew227:deyvin` | Developer: implements tickets, reviews code, writes wiki pages |
| `crew227:dede` | DevOps Engineer: deploys `main` and manages the cloud service |

| Skill | Purpose |
|---|---|
| `crew227:maintain-wiki` | Keeps a repository's `wiki/` true to the code, with a drift check |
| `crew227:create-llm-wiki` | Proposes and builds a `wiki/` for a repository that has none |

### Orchid

A `SessionStart` hook adds the Orchid instructions ([`hooks/orchid.md`](hooks/orchid.md)) to every session. Orchid reads each request, hands it to the right agent and reports back.

Put `[no-agent]` anywhere in a prompt to have plain Claude answer it. The next prompt without the tag goes to Orchid again.

## Install

Needs macOS or Linux, `git`, `python3` (3.9 or later) and [Claude Code](https://code.claude.com/docs).

```bash
claude plugin marketplace add Jefferson227/jefferson227-llm-plugin
claude plugin install crew227@jefferson227
```

Restart Claude Code afterwards.

## Update

```bash
claude plugin marketplace update jefferson227
claude plugin update crew227@jefferson227
```

## Changing this repository

`main` only accepts pull requests. For each change:

1. Create a branch.
2. Raise `version` in `.claude-plugin/plugin.json`, the only place it is set:
   - **major** for a breaking change, such as a renamed agent
   - **minor** for a new or changed component
   - **patch** for fixes, documentation and CI
3. Add a section for that version at the top of `CHANGELOG.md`:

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

6. Open the pull request.

### Keep private data out

This repository is public, and so are its issues and pull requests. Never add email addresses, tokens, absolute home paths or the names of private projects.

In a fresh clone, set the GitHub noreply address before the first commit. It is shown under **Settings > Emails** on GitHub.

```bash
git config user.email "<id>+<username>@users.noreply.github.com"
```
