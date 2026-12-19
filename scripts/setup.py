#!/usr/bin/env python3
"""Apply the shared settings and status line to this machine's Claude Code.

Usage:
  setup.py --dry-run    show what would change
  setup.py              apply it, after backing up every file that changes

The target is $CLAUDE_CONFIG_DIR if set, otherwise ~/.claude. Shared values win over
existing ones, and settings the repository does not mention are left alone.

Exit codes: 0 applied, nothing to do, or dry run finished; 1 could not run.
"""
import argparse
import json
import os
import shlex
import shutil
import stat
import sys
import tempfile
from datetime import datetime
from pathlib import Path

MACHINE = Path(__file__).resolve().parent.parent / "machine"
SETTINGS = "settings.json"
STATUS_LINE = "statusline-command.sh"
NOT_SET = object()


class Failure(Exception):
    """Setup could not run."""


def read_settings(path):
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise Failure(f"{path} is not valid JSON: {error}") from error
    if not isinstance(settings, dict):
        raise Failure(f"{path} must hold a JSON object")
    return settings


def shared_settings(config_dir, is_custom_dir):
    settings = read_settings(MACHINE / SETTINGS)
    if is_custom_dir:
        script = shlex.quote(str(config_dir / STATUS_LINE))
        settings["statusLine"]["command"] = f"bash {script}"
    return settings


def merge(current, shared, prefix=""):
    """Return (merged settings, changes), each change being (key, old value, new value)."""
    merged = dict(current)
    changes = []
    for key, value in shared.items():
        old = current.get(key, NOT_SET)
        if isinstance(old, dict) and isinstance(value, dict):
            merged[key], nested = merge(old, value, f"{prefix}{key}.")
            changes += nested
        elif old != value:
            merged[key] = value
            changes.append((f"{prefix}{key}", old, value))
    return merged, changes


def show(value):
    return "(not set)" if value is NOT_SET else json.dumps(value, ensure_ascii=False)


def stage(path, content):
    """Write the content next to the file it will replace, and return the temporary path."""
    handle, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(content)
        if path.exists():
            temporary.chmod(stat.S_IMODE(path.stat().st_mode))
    except OSError:
        temporary.unlink()
        raise
    return temporary


def back_up(path, timestamp):
    backup = path.with_name(f"{path.name}.crew227-{timestamp}.bak")
    if backup.exists():
        raise Failure(f"backup already exists: {backup}")
    shutil.copy2(path, backup)
    return backup


def write(files):
    """Replace every file, and return (path, backup) for those that already existed."""
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    staged = []
    try:
        # Stage everything first, so that a full disk or a read-only folder changes nothing.
        for path, content in files:
            # Writing through a symlink keeps the link.
            target = Path(os.path.realpath(path))
            staged.append((stage(target, content), target))
        backups = [(path, back_up(path, timestamp)) for path, _ in files if path.exists()]
        for temporary, target in staged:
            os.replace(temporary, target)
    finally:
        for temporary, _ in staged:
            if temporary.exists():
                temporary.unlink()
    return backups


def report(settings_path, changes, files, backups, dry_run):
    if changes:
        print(f"Settings in {settings_path}:")
        for key, old, new in changes:
            print(f"  {key}: {show(old)} -> {show(new)}")
    print("Files to write:" if dry_run else "Files written:")
    for path, _ in files:
        print(f"  {path}")
    if dry_run:
        print("Dry run: nothing was written.")
        return
    if backups:
        print("Backups:")
        for _, backup in backups:
            print(f"  {backup}")
        print("To restore them:")
        for path, backup in backups:
            print(f"  cp {shlex.quote(str(backup))} {shlex.quote(str(path))}")
    print("Restart Claude Code to apply the changes.")


def set_up(dry_run):
    custom_dir = os.environ.get("CLAUDE_CONFIG_DIR")
    config_dir = Path(os.path.abspath(custom_dir)) if custom_dir else Path.home() / ".claude"
    settings_path = config_dir / SETTINGS
    status_line_path = config_dir / STATUS_LINE

    current = read_settings(settings_path) if settings_path.exists() else {}
    merged, changes = merge(current, shared_settings(config_dir, bool(custom_dir)))
    status_line = (MACHINE / STATUS_LINE).read_bytes()

    # The script goes first, so the settings never point to a missing file.
    files = []
    if not status_line_path.exists() or status_line_path.read_bytes() != status_line:
        files.append((status_line_path, status_line))
    if changes:
        content = json.dumps(merged, indent=2, ensure_ascii=False) + "\n"
        files.append((settings_path, content.encode("utf-8")))

    if not files:
        print(f"Nothing to do: {config_dir} is up to date.")
    else:
        backups = []
        if not dry_run:
            config_dir.mkdir(parents=True, exist_ok=True)
            backups = write(files)
        report(settings_path, changes, files, backups, dry_run)

    if shutil.which("jq") is None:
        print("warning: jq is not installed, and the status line needs it", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Apply the shared Claude Code settings.")
    parser.add_argument("--dry-run", action="store_true", help="show changes without writing")
    args = parser.parse_args()
    try:
        set_up(args.dry_run)
    except (Failure, OSError, UnicodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
