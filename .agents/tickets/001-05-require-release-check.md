# 001-05: Make the release check required

- **Spec:** [001 crew227 plugin for Claude Code](../specs/001-crew227-plugin.md)
- **Type:** Chore
- **Priority:** Medium
- **Estimate:** S
- **Depends on:** 001-01
- **Status:** In Progress
- **GitHub issue:** https://github.com/Jefferson227/jefferson227-llm-plugin/issues/5

## Summary
After 001-01 the release check flags an incomplete PR but does not stop it from being merged. Add `release-check` to the existing ruleset as a required status check.

## Scope
- In scope: the ruleset "main: PR only" (id 29959334).
- Out of scope: making `validate` required. It installs the latest Claude Code, so an outside release could block every merge.

## Implementation Notes
- Start only after `release-check` has run on the merged 001-01 PR.
- Get the user's approval before applying, because this changes repository protection.
- Read the ruleset with `gh api`, add one `required_status_checks` rule, and send back the complete list. An update replaces all rules, so keep `deletion`, `non_fast_forward` and `pull_request` as they are.
- Rule parameters: context `release-check`, the `integration_id` of GitHub Actions (read `app.id` from the check run of the 001-01 PR), and `strict_required_status_checks_policy: true`. The strict policy makes a PR update from `main` first, so two PRs cannot both merge with the same version.
- Save the previous ruleset JSON outside the repository, so it can be restored.
- There is no PR. The ticket's status change goes in with the next PR.

## Acceptance Criteria
- [x] The ruleset has its three original rules, unchanged, plus the required check
- [x] The ruleset is still active with no bypass
- [x] A test PR without a version bump cannot be merged, and is then closed
- [ ] The next complete PR can be merged

## Testing
Manual, as in the acceptance criteria.

## Implementation Notes (Developer)
- The blocked merge was shown with PR #11: `release-check` failed and GitHub reported the merge state `BLOCKED`, while `validate` passed. No merge was attempted. The PR was closed and its branch deleted.
- To undo, remove the `required_status_checks` rule from the ruleset. The other rules are as they were.
