# 001-01: Plugin skeleton and release check

- **Spec:** [001 crew227 plugin for Claude Code](../specs/001-crew227-plugin.md)
- **Type:** Feature
- **Priority:** High
- **Estimate:** M
- **Depends on:** none
- **Status:** In Progress
- **GitHub issue:** https://github.com/Jefferson227/jefferson227-llm-plugin/issues/1

## Summary
Make the repository an installable, still empty, Claude Code plugin and marketplace. Add the changelog and the GitHub Actions check that flags PRs without a changelog section or a version bump, so every later PR is covered.

## Scope
- In scope: manifests, README, changelog, release check, PR workflow, committing `.agents/`.
- Out of scope: agents, skills, hook, setup script, ruleset changes.

## Implementation Notes
- `.claude-plugin/plugin.json`: `name` `crew227`, `version` `0.1.0`, `description`, `author.name` `Jefferson227` (no email), `repository`.
- `.claude-plugin/marketplace.json`: `name` `jefferson227`, `description`, `owner.name`, one plugin `crew227` with `source` `"./"`. Set no `version` there.
- `README.md`:
  - Change the title from the old name to `jefferson227-llm-plugin`.
  - Install and update commands from spec section 7.3, without the setup script, which comes in 001-04.
  - A "Changing this repository" section: branch and PR, version rules, changelog format, `claude --plugin-dir .` for local testing, no private data, and setting the GitHub noreply address in a fresh clone.
- `CHANGELOG.md`: first section `0.1.0`, in the format of spec section 7.2.
- `scripts/check_release.py`: rules in spec section 7.3. Python standard library only. Compare versions as integers, so `0.10.0` is higher than `0.9.0`.
- `.github/workflows/pr.yml`: jobs named `release-check` and `validate`, on `pull_request`, with `permissions: contents: read`. `release-check` needs the base branch in its checkout (`fetch-depth: 0`). `validate` installs `@anthropic-ai/claude-code` from npm; validation passed locally with an empty config directory, so it should need no login.
- Do not add a `CLAUDE.md` at the repository root.
- Include `.agents/` in this PR.

## Acceptance Criteria
- [ ] `claude plugin validate --strict .` passes
- [ ] From the PR branch, adding the marketplace by local path and installing `crew227@jefferson227` works in a temporary `CLAUDE_CONFIG_DIR`
- [ ] `release-check` and `validate` run and pass on this PR
- [ ] `check_release.py` fails, naming the problem, when the version is not raised, the changelog section is missing or empty, or the two versions differ
- [ ] The README title and install commands use the current repository name
- [ ] No email address, token or absolute home path in any committed file

## Testing
Unit tests in `tests/` for `check_release.py`, using temporary git repositories: base without `plugin.json`, version raised, unchanged, lowered, `0.9.0` to `0.10.0`, malformed version, missing section, empty section, version set in `marketplace.json`.

## Implementation Notes (Developer)
- **Update command:** spec section 7.3 lists only `claude plugin update`. With Claude Code 2.1.353 and a git-hosted marketplace, that command alone reported the old version as the latest. The README therefore runs `claude plugin marketplace update jefferson227` first.
- **Workflow triggers:** `pr.yml` also runs on `edited`, so the release check runs again when a stacked PR is retargeted to `main`.
- **Exit codes:** `check_release.py` returns `2` when it cannot run (unknown base, invalid JSON), so that differs from an incomplete PR (`1`).
