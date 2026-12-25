"""v0.35: nothing that tells people about the project stays a version behind, and the page publishes itself."""
import re
import unittest
from pathlib import Path

from voznativa import __version__

ROOT = Path(__file__).resolve().parents[1]
ROUND = "v" + ".".join(__version__.split(".")[:2])
SHORT = re.match(r"\d+\.\d+\.\d+", __version__).group(0)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class NothingIsBehind(unittest.TestCase):
    def test_the_changelog_opens_with_the_version_of_the_code(self):
        self.assertTrue(re.search(r"(?m)^## (\S+)", read("CHANGELOG.md")).group(1).startswith(__version__))

    def test_the_roadmap_and_the_index_of_the_documents_have_it(self):
        self.assertIn(f"## v{SHORT}", read("ROADMAP.md"))
        self.assertIn(f"releases/{ROUND}/AUDIT.md", read("docs/README.md"))

    def test_readme_and_skill_name_it(self):
        self.assertIn(f"`{__version__}`", read("README.md"))
        self.assertIn(f'version: "{__version__}"', read("SKILL.md"))
        self.assertIn(f"docs/releases/{ROUND}/PROMISE_MATRIX.md", read("README.md"))

    def test_every_command_the_skill_tells_an_agent_to_run_exists(self):
        from voznativa.cli import build_parser
        known = next(a for a in build_parser()._actions if a.__class__.__name__ == "_SubParsersAction").choices
        told = set(re.findall(r"\$VN ([a-z][a-z-]+)", read("SKILL.md")))
        self.assertGreater(len(told), 5)
        self.assertEqual(told - set(known), set())


class ThePagePublishesItself(unittest.TestCase):
    def test_a_push_to_main_builds_checks_and_only_then_publishes(self):
        flow = read(".github/workflows/pages.yml")
        self.assertRegex(flow, r"push:\s+branches: \[main\]")
        for path in ("site/**", "voznativa/**", "README.md", "scripts/build_site_demo.py"):
            self.assertIn(f'- "{path}"', flow)
        steps = [flow.index(s) for s in ("scripts/build_site_demo.py\n      - name", "evals/test_v027_site.py", "deploy-pages")]
        self.assertEqual(steps, sorted(steps))


if __name__ == "__main__":
    unittest.main()
