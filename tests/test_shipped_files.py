import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHIPPED_FOLDERS = ("agents", "skills", "hooks", "machine", "scripts")

# The personal copies in ~/.claude do not exist on a machine that only has the plugin.
FORBIDDEN = re.compile(r"(?:~|\$HOME|\$\{HOME\})/\.claude/(?:skills|agents)/|/Users/\w|/home/\w|/root/")


def shipped_files():
    for folder in SHIPPED_FOLDERS:
        for path in sorted((ROOT / folder).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                yield path


class ShippedFilesTest(unittest.TestCase):
    def test_no_path_that_only_exists_on_one_machine(self):
        for path in shipped_files():
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
                with self.subTest(file=str(path.relative_to(ROOT)), line=number):
                    self.assertNotRegex(line, FORBIDDEN)

    def test_scan_recognises_forbidden_paths(self):
        for text in (
            "~/.claude/skills/x",
            "$HOME/.claude/agents/x",
            "/Users/" + "someone",
            "/home/" + "someone",
        ):
            with self.subTest(text=text):
                self.assertRegex(text, FORBIDDEN)
        self.assertNotRegex("bash ~/.claude/statusline-command.sh", FORBIDDEN)


if __name__ == "__main__":
    unittest.main()
