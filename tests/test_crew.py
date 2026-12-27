import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = sorted((ROOT / "agents").glob("*.md"))

DESCRIPTION_NAME = re.compile(r"^description: (\w+),", re.MULTILINE)
CREW_SECTION = re.compile(r"^## The crew\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)


class CrewTest(unittest.TestCase):
    def test_every_agent_names_the_whole_crew(self):
        texts = {path.stem: path.read_text(encoding="utf-8") for path in AGENTS}
        names = {}
        for agent, text in texts.items():
            match = DESCRIPTION_NAME.search(text)
            self.assertIsNotNone(match, f"{agent}: the description must start with '<Name>, '")
            names[agent] = match.group(1)
        self.assertTrue(names)

        for agent, text in texts.items():
            section = CREW_SECTION.search(text)
            self.assertIsNotNone(section, f"{agent}: no 'The crew' section")
            for name in names.values():
                with self.subTest(agent=agent, name=name):
                    self.assertIn(f"- **{name}** (", section.group(1))

    def test_readme_names_every_agent(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for path in AGENTS:
            with self.subTest(agent=path.stem):
                self.assertIn(f"`crew227:{path.stem}`", readme)


if __name__ == "__main__":
    unittest.main()
