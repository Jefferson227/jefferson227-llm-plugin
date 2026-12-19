#!/usr/bin/env python3
"""Check that a pull request bumps the plugin version and describes it in the changelog.

Usage (from anywhere inside the repository):
  check_release.py --base GIT_REF

The working tree is compared with GIT_REF, the branch the pull request targets.

Exit codes: 0 ready to release, 1 something is missing, 2 could not run.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

PLUGIN = ".claude-plugin/plugin.json"
MARKETPLACE = ".claude-plugin/marketplace.json"
CHANGELOG = "CHANGELOG.md"

VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
HEADING = re.compile(r"## \[([^\]]+)\] - ([0-9]{4}-[0-9]{2}-[0-9]{2})")


class Failure(Exception):
    """The check could not run."""


def git(root, *args):
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8"
    )
    if result.returncode != 0:
        raise Failure(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout


def parse_version(value):
    """Return the version as a tuple of integers, or None when it is malformed."""
    match = VERSION.fullmatch(value) if isinstance(value, str) else None
    return tuple(map(int, match.groups())) if match else None


def load_object(text, label):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise Failure(f"{label} is not valid JSON: {error}") from error
    if not isinstance(data, dict):
        raise Failure(f"{label} must hold a JSON object")
    return data


def read_base_version(root, base):
    """Return the version on the base, or None when the base has no plugin.json."""
    git(root, "rev-parse", "--verify", f"{base}^{{commit}}")
    if not git(root, "ls-tree", "--name-only", base, "--", PLUGIN).strip():
        return None
    label = f"{PLUGIN} on {base}"
    version = load_object(git(root, "show", f"{base}:{PLUGIN}"), label).get("version")
    if parse_version(version) is None:
        raise Failure(f"{label} has an invalid version: {version!r}")
    return version


def check_version(version, base_version):
    parsed = parse_version(version)
    if parsed is None:
        return [f"{PLUGIN}: version must be MAJOR.MINOR.PATCH, found {version!r}"]
    if base_version is not None and parsed <= parse_version(base_version):
        return [f"{PLUGIN}: version {version} must be higher than {base_version} on the base branch"]
    return []


def is_date(text):
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def check_changelog(text, version):
    expected = f"## [{version}] - YYYY-MM-DD"
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith("## ")), None)
    if start is None:
        return [f"{CHANGELOG}: no version section found, expected '{expected}'"]

    heading = lines[start].rstrip()
    match = HEADING.fullmatch(heading)
    if match is None or match.group(1) != version or not is_date(match.group(2)):
        return [f"{CHANGELOG}: the first section must be '{expected}', found '{heading}'"]

    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        if re.match(r"[-*] +\S", line):
            return []
    return [f"{CHANGELOG}: the section for {version} has no entries"]


def check_marketplace(marketplace):
    return [
        f"{MARKETPLACE}: remove the version of '{plugin.get('name')}', it is set in {PLUGIN} only"
        for plugin in marketplace.get("plugins", [])
        if "version" in plugin
    ]


def check(root, base):
    """Return the list of problems found."""
    base_version = read_base_version(root, base)
    plugin = load_object((root / PLUGIN).read_text(encoding="utf-8"), PLUGIN)
    marketplace = load_object((root / MARKETPLACE).read_text(encoding="utf-8"), MARKETPLACE)
    changelog = root / CHANGELOG
    changelog_text = changelog.read_text(encoding="utf-8") if changelog.is_file() else ""

    version = plugin.get("version")
    return [
        *check_version(version, base_version),
        *check_changelog(changelog_text, version),
        *check_marketplace(marketplace),
    ]


def main():
    parser = argparse.ArgumentParser(description="Check the version bump and changelog section.")
    parser.add_argument("--base", required=True, metavar="GIT_REF", help="branch the PR targets")
    args = parser.parse_args()
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip())
        problems = check(root, args.base)
    except (Failure, OSError, UnicodeDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for problem in problems:
        print(f"error: {problem}", file=sys.stderr)
    if not problems:
        print("Release check passed.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
