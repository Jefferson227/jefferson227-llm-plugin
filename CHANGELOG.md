# Changelog

Every pull request adds a section here, newest first. The format is described in the [README](README.md#changing-this-repository).

## [0.6.0] - 2026-12-27
### Added
- Agent `crew227:denise`, a Designer. She writes a design document and HTML mockups to `.agents/design/` before a screen is built, and looks after the project's design system.
- Denise reviews every crew pull request that visibly changes the UI. It is merged only after she approves; her polish findings do not block.
- A test that every agent and the README name the whole crew.

### Changed
- Solene designs how something is built, and Denise how it looks and feels. You approve the spec and the design together.

## [0.5.0] - 2026-12-20
### Added
- Deyvin writes `CODE_STANDARDS.md` in a repository before changing its code, based on the existing code.
- The whole crew shares short notes across sessions in `.agents/memory/`.
- A Deyvin who did not write the code reviews each pull request the crew opens, and merges it when every finding is addressed and the tests pass. This includes merges that deploy by themselves, unless you asked to be pinged first or the deploy would do something destructive or irreversible.

### Changed
- One spec is now one GitHub issue and one pull request. Solene's specs are shorter and written to be the issue text.
- Implementing a spec includes opening its pull request. Branches always start from `main`.
- Commits and pull requests carry no AI attribution. The shared settings now also turn off the attribution lines and claude.ai session links that Claude Code adds by default. **Run setup again on each machine** to apply this, as described in the README.

### Removed
- Tickets. Existing files in `.agents/tickets/` stay as history.

## [0.4.2] - 2026-12-20
### Changed
- The README explains when auto-update runs and how to load the new version. Nothing changes in the plugin itself.

## [0.4.1] - 2026-12-19
### Changed
- `main` now requires a passing `release-check` and an up-to-date branch before a merge. Nothing changes in the plugin itself.

## [0.4.0] - 2026-12-19
### Added
- `scripts/setup.py`, which applies the shared settings and status line to a machine. Run it once per machine, as described in the README.
- The shared settings and status line script, in `machine/`. The settings turn on auto-update for this marketplace.

## [0.3.0] - 2026-12-19
### Added
- A `SessionStart` hook that loads the Orchid instructions, with the `[no-agent]` opt-out.

## [0.2.0] - 2026-12-18
### Added
- Agents `crew227:solene`, `crew227:deyvin` and `crew227:dede`.
- Skills `crew227:maintain-wiki` and `crew227:create-llm-wiki`.
- A test that keeps paths from one machine out of the shipped files.

## [0.1.0] - 2026-12-18
### Added
- Plugin and marketplace manifests, so `crew227@jefferson227` can be installed.
- A release check that flags pull requests without a version bump or a changelog section.
- The design spec and tickets in `.agents/`.
