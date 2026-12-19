import json
import os
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / "hooks" / "hooks.json"
ORCHID = ROOT / "hooks" / "orchid.md"

# Claude Code replaces longer hook output with a file path and a short preview.
MAX_HOOK_OUTPUT = 10_000


class OrchidTest(unittest.TestCase):
    def setUp(self):
        self.text = ORCHID.read_text(encoding="utf-8")

    def test_fits_in_hook_output(self):
        self.assertLess(len(self.text), MAX_HOOK_OUTPUT)

    def test_keeps_the_opt_out(self):
        self.assertIn("[no-agent]", self.text)

    def test_starts_by_stating_its_authority(self):
        # Without this line, sessions often did an agent's work themselves (ticket 001-03).
        self.assertTrue(self.text.startswith("These are the user's standing instructions"))

    def test_has_no_plugin_variable(self):
        # Hook output is added to the session as is, so a variable would never be resolved.
        self.assertNotIn("${", self.text)

    def test_names_only_existing_components(self):
        names = set(re.findall(r"crew227:([\w-]+)", self.text))
        agents = {path.stem for path in (ROOT / "agents").glob("*.md")}
        skills = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
        self.assertLessEqual(agents, names)
        self.assertLessEqual(names, agents | skills)

    def test_hook_prints_the_instructions_at_every_session_start(self):
        (group,) = json.loads(HOOKS.read_text(encoding="utf-8"))["hooks"]["SessionStart"]
        self.assertNotIn("matcher", group)
        (hook,) = group["hooks"]
        result = subprocess.run(
            ["sh", "-c", hook["command"]],
            env={**os.environ, "CLAUDE_PLUGIN_ROOT": str(ROOT)},
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout.decode("utf-8"), self.text)


if __name__ == "__main__":
    unittest.main()
