"""The Skill as an agent receives it: installed in a host folder by ``scripts/install_skill.py``, outside the repository.

Found in the Assertiva dogfood (integral round, 20/12/2026): the suite tested the engine from the checkout and the
wheel, never the installed Skill, and the installed copy had broken references, among them the document SKILL.md
tells the agent to read on a regional request (``docs/evidence/REGIONAL_EVIDENCE.md``)."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from install_skill import install_skill  # noqa: E402

LINK = re.compile(r"\]\(([^)#\s]+)\)")
CODE_PATH = re.compile(r"`((?:docs|references|scripts|evals|assets|agents|voznativa)/[\w./-]+\.\w+)`")


@unittest.skipUnless((ROOT / "voznativa").is_dir(), "the suite runs against an installed wheel: the tree has no "
                                                    "source package to install as a Skill")
class InstalledSkill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.skill = install_skill(ROOT, Path(cls._tmp.name) / "host", "claude")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_every_path_the_skill_and_its_references_cite_exists_in_the_installed_copy(self):
        broken = []
        for doc in [self.skill / "SKILL.md", *sorted((self.skill / "references").rglob("*.md"))]:
            text = doc.read_text(encoding="utf-8")
            for ref in sorted(set(LINK.findall(text)) | set(CODE_PATH.findall(text))):
                if ref.startswith(("http:", "https:", "mailto:")):
                    continue
                # a link is relative to its document; a code path names a file from the Skill's root
                if not ((doc.parent / ref).exists() or (self.skill / ref).exists()):
                    broken.append(f"{doc.relative_to(self.skill).as_posix()} -> {ref}")
        self.assertEqual(broken, [])

    def test_the_installed_cli_runs_from_the_installed_copy_outside_the_repository(self):
        cli = self.skill / "scripts" / "voznativa_cli.py"
        with tempfile.TemporaryDirectory() as work:
            where = subprocess.run(
                [sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import _bootstrap, voznativa; "
                 "print(voznativa.__file__)", str(cli.parent)], cwd=work, capture_output=True, text=True)
            self.assertTrue(Path(where.stdout.strip()).resolve().is_relative_to(self.skill.resolve()), where.stdout)
            original, candidate = Path(work, "texto.txt"), Path(work, "final.txt")
            original.write_text("A feira de mudas não abre em feriados.", encoding="utf-8")
            candidate.write_text("A feira de mudas abre em feriados.", encoding="utf-8")
            for args, code in ((["diagnose", str(original)], 0), (["compare", str(original), str(original)], 0),
                               (["compare", str(original), str(candidate)], 1)):
                with self.subTest(args=args[0]):
                    done = subprocess.run([sys.executable, str(cli), *args], cwd=work, capture_output=True)
                    self.assertEqual(done.returncode, code, done.stderr.decode("utf-8", "replace")[-400:])


if __name__ == "__main__":
    unittest.main()
