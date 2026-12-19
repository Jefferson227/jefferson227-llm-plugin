import json
import os
import shlex
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "setup.py"
SHARED = json.loads((ROOT / "machine" / "settings.json").read_text(encoding="utf-8"))
STATUS_LINE = (ROOT / "machine" / "statusline-command.sh").read_bytes()


class SetupTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.use_config_dir(self.home / "config")

    def use_config_dir(self, path):
        self.config = path
        self.settings = path / "settings.json"
        self.status_line = path / "statusline-command.sh"

    def write_settings(self, value):
        self.config.mkdir(exist_ok=True)
        text = value if isinstance(value, str) else json.dumps(value)
        self.settings.write_text(text, encoding="utf-8")

    def read_settings(self):
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def snapshot(self):
        return {
            path.relative_to(self.home): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.home.rglob("*")
            if path.is_file()
        }

    def backups(self):
        return sorted(self.config.glob("*.bak"))

    def run_setup(self, *args, expected=0, env=None):
        environment = {
            **os.environ,
            "HOME": str(self.home),
            "CLAUDE_CONFIG_DIR": str(self.config),
            # Some Python builds cache bytecode under HOME, which would show up in snapshots.
            "PYTHONDONTWRITEBYTECODE": "1",
            **(env or {}),
        }
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.home,
            env=environment,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        return result

    def test_no_existing_files(self):
        self.run_setup()
        self.assertEqual(self.status_line.read_bytes(), STATUS_LINE)
        settings = self.read_settings()
        self.assertEqual(settings.keys(), SHARED.keys())
        self.assertEqual(settings["model"], SHARED["model"])
        self.assertEqual(self.backups(), [])

    def test_default_directory_keeps_the_portable_status_line_command(self):
        self.use_config_dir(self.home / ".claude")
        self.run_setup(env={"CLAUDE_CONFIG_DIR": ""})
        self.assertEqual(self.read_settings(), SHARED)

    def test_config_directory_with_a_space(self):
        self.use_config_dir(self.home / "my config")
        self.run_setup()
        command = self.read_settings()["statusLine"]["command"]
        self.assertEqual(shlex.split(command), ["bash", str(self.status_line)])

    def test_unrelated_settings_are_kept_and_not_printed(self):
        self.write_settings({"env": {"PRIVATE": "hidden"}, "theme": "hidden"})
        output = self.run_setup().stdout
        settings = self.read_settings()
        self.assertEqual(settings["env"], {"PRIVATE": "hidden"})
        self.assertEqual(settings["theme"], "hidden")
        self.assertNotIn("hidden", output)

    def test_nested_settings_are_merged(self):
        other_marketplace = {"source": {"source": "github", "repo": "someone/other"}}
        self.write_settings(
            {
                "modelSettings": {"other-model": {"effortLevel": "low"}},
                "extraKnownMarketplaces": {"other": other_marketplace},
            }
        )
        output = self.run_setup().stdout
        settings = self.read_settings()
        self.assertEqual(
            settings["modelSettings"],
            {"other-model": {"effortLevel": "low"}, **SHARED["modelSettings"]},
        )
        self.assertEqual(
            settings["extraKnownMarketplaces"],
            {"other": other_marketplace, **SHARED["extraKnownMarketplaces"]},
        )
        self.assertNotIn("other-model", output)

    def test_shared_value_wins_and_is_reported(self):
        self.write_settings({"model": "machine-model"})
        output = self.run_setup().stdout
        self.assertEqual(self.read_settings()["model"], SHARED["model"])
        self.assertIn(f'model: "machine-model" -> "{SHARED["model"]}"', output)

    def test_changed_files_are_backed_up_and_keep_their_permissions(self):
        self.write_settings({"model": "machine-model"})
        self.status_line.write_text("old script")
        originals = {path.name: path.read_bytes() for path in (self.settings, self.status_line)}
        self.settings.chmod(0o600)
        output = self.run_setup().stdout
        backups = self.backups()
        self.assertEqual(len(backups), 2)
        for backup in backups:
            name = backup.name.split(".crew227-")[0]
            self.assertEqual(backup.read_bytes(), originals[name])
            self.assertIn(f"cp {shlex.quote(str(backup))}", output)
        self.assertEqual(stat.S_IMODE(self.settings.stat().st_mode), 0o600)

    def test_only_changed_files_are_backed_up(self):
        self.run_setup()
        self.status_line.write_text("old script")
        self.run_setup()
        (backup,) = self.backups()
        self.assertTrue(backup.name.startswith("statusline-command.sh.crew227-"))

    def test_second_run_writes_nothing(self):
        self.write_settings({"theme": "dark"})
        self.run_setup()
        before = self.snapshot()
        self.assertIn("Nothing to do", self.run_setup().stdout)
        self.assertEqual(self.snapshot(), before)

    def test_dry_run_shows_the_same_changes_and_writes_nothing(self):
        self.write_settings({"model": "machine-model"})
        before = self.snapshot()
        preview = self.run_setup("--dry-run").stdout
        self.assertEqual(self.snapshot(), before)
        applied = self.run_setup().stdout

        def changes(output):
            return [line for line in output.splitlines() if " -> " in line]

        self.assertTrue(changes(preview))
        self.assertEqual(changes(preview), changes(applied))

    def test_dry_run_does_not_create_the_config_directory(self):
        self.run_setup("--dry-run")
        self.assertFalse(self.config.exists())

    def test_invalid_settings_stop_before_writing(self):
        for text in ("{not json", "", "[]"):
            with self.subTest(text=text):
                self.write_settings(text)
                before = self.snapshot()
                self.assertIn("error:", self.run_setup(expected=1).stderr)
                self.assertEqual(self.snapshot(), before)

    def test_failed_write_leaves_every_file_untouched(self):
        if os.geteuid() == 0:
            self.skipTest("root can write to a read-only folder")
        self.write_settings({"model": "machine-model"})
        before = self.snapshot()
        self.config.chmod(0o500)
        self.addCleanup(self.config.chmod, 0o700)
        self.run_setup(expected=1)
        self.assertEqual(self.snapshot(), before)

    def test_symlinked_settings_stay_a_link(self):
        target = self.home / "dotfiles" / "settings.json"
        target.parent.mkdir()
        target.write_text('{"theme": "dark"}')
        self.config.mkdir()
        self.settings.symlink_to(target)
        self.run_setup()
        self.assertTrue(self.settings.is_symlink())
        settings = json.loads(target.read_text())
        self.assertEqual(settings["theme"], "dark")
        self.assertEqual(settings["model"], SHARED["model"])
        self.assertEqual(self.backups()[0].read_text(), '{"theme": "dark"}')

    def test_missing_jq_is_only_a_warning(self):
        result = self.run_setup(env={"PATH": str(self.home)})
        self.assertIn("jq is not installed", result.stderr)
        self.assertTrue(self.settings.exists())


if __name__ == "__main__":
    unittest.main()
