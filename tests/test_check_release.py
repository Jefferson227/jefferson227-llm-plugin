import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_release.py"


def changelog(version, entries="### Added\n- Something.\n"):
    return f"# Changelog\n\n## [{version}] - 2026-01-02\n{entries}\n"


class CheckReleaseTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "-q")
        self.git("commit", "-q", "--allow-empty", "-m", "empty")
        self.git("branch", "empty")

    def git(self, *args):
        identity = ["-c", "user.name=Test", "-c", "user.email=test", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "-C", str(self.root), *identity, *args], check=True)

    def write(self, version, changelog_text=None, marketplace_entry=None):
        manifests = self.root / ".claude-plugin"
        manifests.mkdir(exist_ok=True)
        (manifests / "plugin.json").write_text(json.dumps({"name": "x", "version": version}))
        entry = {"name": "x", "source": "./", **(marketplace_entry or {})}
        (manifests / "marketplace.json").write_text(json.dumps({"plugins": [entry]}))
        text = changelog(version) if changelog_text is None else changelog_text
        (self.root / "CHANGELOG.md").write_text(text)

    def commit_base(self, version):
        self.write(version)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("branch", "base")

    def run_check(self, base="base"):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--base", base],
            cwd=self.root,
            capture_output=True,
            text=True,
        )

    def assert_passes(self, base="base"):
        result = self.run_check(base)
        self.assertEqual(result.returncode, 0, result.stderr)

    def assert_fails(self, message):
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(message, result.stderr)

    def test_base_without_plugin_manifest(self):
        self.write("0.1.0")
        self.assert_passes("empty")

    def test_version_raised(self):
        self.commit_base("0.1.0")
        self.write("0.2.0")
        self.assert_passes()

    def test_versions_are_compared_as_numbers(self):
        self.commit_base("0.9.0")
        self.write("0.10.0")
        self.assert_passes()

    def test_version_unchanged(self):
        self.commit_base("0.1.0")
        self.assert_fails("version 0.1.0 must be higher than 0.1.0")

    def test_version_lowered(self):
        self.commit_base("0.10.0")
        self.write("0.9.0")
        self.assert_fails("version 0.9.0 must be higher than 0.10.0")

    def test_malformed_versions(self):
        self.commit_base("0.1.0")
        for version in ("0.2", "v0.2.0", "0.2.0-beta", "0.02.0", "", None):
            with self.subTest(version=version):
                self.write(version)
                self.assert_fails("version must be MAJOR.MINOR.PATCH")

    def test_changelog_has_no_section(self):
        self.commit_base("0.1.0")
        for text in ("", "# Changelog\n"):
            with self.subTest(text=text):
                self.write("0.2.0", text)
                self.assert_fails("no version section found")

    def test_changelog_file_is_missing(self):
        self.commit_base("0.1.0")
        self.write("0.2.0")
        (self.root / "CHANGELOG.md").unlink()
        self.assert_fails("no version section found")

    def test_changelog_still_starts_with_the_previous_version(self):
        self.commit_base("0.1.0")
        self.write("0.2.0", changelog("0.1.0"))
        self.assert_fails("the first section must be '## [0.2.0] - YYYY-MM-DD'")

    def test_changelog_section_is_not_the_first(self):
        self.commit_base("0.1.0")
        self.write("0.2.0", changelog("0.1.0") + changelog("0.2.0"))
        self.assert_fails("the first section must be '## [0.2.0] - YYYY-MM-DD'")

    def test_changelog_date_is_invalid(self):
        self.commit_base("0.1.0")
        for date in ("2026-13-01", "01/02/2026"):
            with self.subTest(date=date):
                self.write("0.2.0", f"## [0.2.0] - {date}\n- Something.\n")
                self.assert_fails("the first section must be")

    def test_changelog_section_is_empty(self):
        self.commit_base("0.1.0")
        self.write("0.2.0", changelog("0.2.0", "### Added\n") + changelog("0.1.0"))
        self.assert_fails("the section for 0.2.0 has no entries")

    def test_version_set_in_marketplace(self):
        self.commit_base("0.1.0")
        self.write("0.2.0", marketplace_entry={"version": "0.2.0"})
        self.assert_fails("remove the version of 'x'")

    def test_every_problem_is_reported(self):
        self.commit_base("0.1.0")
        self.write("0.1.0", "", {"version": "0.1.0"})
        self.assertEqual(self.run_check().stderr.count("error:"), 3)

    def test_unknown_base_cannot_run(self):
        self.write("0.1.0")
        result = self.run_check("missing")
        self.assertEqual(result.returncode, 2)
        self.assertIn("error:", result.stderr)


if __name__ == "__main__":
    unittest.main()
