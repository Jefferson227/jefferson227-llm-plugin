#!/usr/bin/env python3
"""Report wiki pages whose covered code changed after the page last did.

Usage (from anywhere inside the repository):
  wiki_drift.py                        check every page under wiki/
  wiki_drift.py --bump PAGE [PAGE...]  mark pages as checked and still correct

Exit codes: 0 no drift, 1 pages need attention, 2 could not run.

A page is compared through git history, so `verified` is never parsed: bumping it
matters only because it changes the page, which resets the page's baseline.
"""
import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

WIKI = "wiki"
# Navigation and schema files describe the wiki, not the code.
NOT_PAGES = {"index.md", "log.md", "agents.md", "claude.md", "gemini.md"}
MAX_COMMITS_SHOWN = 5


class Failure(Exception):
    pass


def git(root, *args):
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8"
    )
    if result.returncode != 0:
        raise Failure(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout


def split_frontmatter(text):
    """Return (frontmatter lines, body), or (None, text) when there is none."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return None, text
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return lines[1:i], "".join(lines[i + 1 :])
    return None, text


def clean(item):
    item = item.strip()
    if item[:1] in ("'", '"'):
        end = item.find(item[0], 1)
        return item[1:end] if end > 0 else item[1:]
    return re.split(r"\s+#", item)[0].strip()


def read_covers(frontmatter):
    """Return the `covers` globs, or None when the key is missing."""
    for i, line in enumerate(frontmatter or []):
        if not line.startswith("covers:"):
            continue
        value = line[len("covers:") :].strip()
        if value.startswith("["):
            inner = value[1:].rsplit("]", 1)[0]
            return [c for c in map(clean, inner.split(",")) if c]
        if value and not value.startswith("#"):
            return [clean(value)]
        items = []
        for following in frontmatter[i + 1 :]:
            stripped = following.strip()
            if stripped.startswith("- "):
                items.append(clean(stripped[2:]))
            elif stripped and not stripped.startswith("#"):
                break
        return items or None
    return None


def pathspec(glob):
    return f":(top,glob){glob.strip('/')}"


def is_dirty(root, *specs):
    return bool(git(root, "status", "--porcelain", "-uall", "--", *specs).strip())


def check_page(root, page):
    """Return (state, details) for a page given as a repo-relative path."""
    text = (root / page).read_text(encoding="utf-8")
    covers = read_covers(split_frontmatter(text)[0])
    if covers is None:
        return "NO COVERS", ["add `covers:` to the frontmatter (`covers: []` if no code applies)"]

    details = []
    live = []
    for glob in covers:
        if git(root, "ls-files", "-co", "--exclude-standard", "--", pathspec(glob)).strip():
            live.append(pathspec(glob))
        else:
            details.append(f"covers matches no file: {glob}")
    state = "BROKEN COVERS" if details else "OK"

    # A page being edited right now is assumed to be getting its update.
    literal_page = f":(top,literal){page}"
    if not live or is_dirty(root, literal_page):
        return state, details

    baseline = git(root, "log", "-1", "--format=%H", "--", literal_page).strip()
    if not baseline:
        return "NOT TRACKED", details + ["page is ignored by git, so drift cannot be checked"]

    commits = git(
        root, "log", "--format=%h %s", f"{baseline}..HEAD", "--", *live
    ).splitlines()
    dirty = is_dirty(root, *live)
    if commits or dirty:
        state = "STALE" if state == "OK" else f"STALE, {state}"
        details += commits[:MAX_COMMITS_SHOWN]
        if len(commits) > MAX_COMMITS_SHOWN:
            details.append(f"... and {len(commits) - MAX_COMMITS_SHOWN} more commits")
        if dirty:
            details.append("uncommitted changes in covered files")
    return state, details


def check(root):
    wiki = root / WIKI
    if not wiki.is_dir():
        print("No wiki/ folder in this repository; nothing to check.")
        return 0
    if git(root, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise Failure("shallow clone: history is incomplete, run `git fetch --unshallow` first")
    git(root, "rev-parse", "--verify", "HEAD")

    pages = sorted(
        p.relative_to(root).as_posix()
        for p in wiki.rglob("*.md")
        if p.name.lower() not in NOT_PAGES
    )
    flagged = 0
    for page in pages:
        state, details = check_page(root, page)
        if state == "OK":
            continue
        flagged += 1
        print(f"{state}: {page}")
        for detail in details:
            print(f"    {detail}")
    print(f"{len(pages)} page(s) checked, {flagged} need attention.")
    return 1 if flagged else 0


def bump(root, names):
    wiki = (root / WIKI).resolve()
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    updates = []
    # Validate everything first so a bad argument leaves no page half-processed.
    for name in names:
        path = next((p for p in (Path(name), root / name) if p.is_file()), None)
        if path is None or wiki not in path.resolve().parents:
            raise Failure(f"not a page under {WIKI}/: {name}")
        frontmatter, body = split_frontmatter(path.read_text(encoding="utf-8"))
        if frontmatter is None:
            raise Failure(f"page has no frontmatter: {name}")
        kept = [line for line in frontmatter if not line.startswith("verified:")]
        updates.append((path, "".join(["---\n", *kept, f"verified: {stamp}\n", "---\n", body])))
    for path, text in updates:
        path.write_text(text, encoding="utf-8")
        print(f"verified {stamp}: {path.resolve().relative_to(root.resolve())}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Find wiki pages the code has outgrown.")
    parser.add_argument("--bump", nargs="+", metavar="PAGE", help="mark pages as still correct")
    args = parser.parse_args()
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip())
        return bump(root, args.bump) if args.bump else check(root)
    except (Failure, OSError, UnicodeDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
