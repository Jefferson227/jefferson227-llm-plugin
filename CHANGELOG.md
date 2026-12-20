# Changelog

Every pull request adds a section here, newest first. The format is described in the [README](README.md#changing-this-repository).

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
