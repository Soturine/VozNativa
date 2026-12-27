"""The study of private documents reads them on this machine and lets out only totals. Every document here is invented."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "evals")]

import private_pilot as pilot  # noqa: E402
from test_v012_documents import body, write  # noqa: E402
from test_v09_docx import PARTS, para  # noqa: E402

NAME = "Zenobia Quartzo"
WORDS = "forno argila lenha tijolo barro cinza chama telha pote jarro prato tampa".split()


def passage(n: int) -> str:
    """An invented report about kilns, with other words in each document."""
    a, b, c = (WORDS[(n * k + k) % len(WORDS)] for k in (1, 3, 5))
    return (f"A oficina de {NAME} mediu {n + 20} amostras de {a} e {b} em março, e a temperatura do forno {n} não passou de {n + 700} graus durante a queima. "
            f"O resultado sugere que o {c} número {n} pode reduzir as trincas, mas a causa ainda não foi confirmada pela equipe da oficina.")


def run(*args) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = pilot.main([str(a) for a in args])
    return code, out.getvalue()


class PrivatePilot(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.docs, self.work = self.base / "docs", self.base / "work"
        self.docs.mkdir()

    def fill(self, count: int) -> None:
        for n in range(count):
            (self.docs / f"{NAME} {n}.txt").write_text("\n\n".join(passage(n * 10 + k) for k in range(4)), encoding="utf-8")

    def test_totals_go_out_and_names_and_passages_do_not(self):
        self.fill(4)
        write(self.docs / f"{NAME}.docx", dict(PARTS, **{"word/document.xml": body(*(para(passage(90 + k)) for k in range(3)))}))
        (self.docs / f"quebrado {NAME}.docx").write_bytes(b"not a document")
        (self.docs / "foto.png").write_bytes(b"0")
        before = {p.name: p.read_bytes() for p in self.docs.iterdir()}
        code, shown = run("--dir", self.docs, "--work", self.work, "--consent", "--export", self.base / "public.json")
        self.assertEqual(code, 0, shown)
        total = json.loads(shown)
        self.assertEqual((total["files"], total["count"]["documents"], sum(total["not_read"].values())), (6, 5, 1))
        self.assertEqual((total["count"]["preserve_changed"], total["count"].get("docx_copy_differs")), (0, 0))
        self.assertEqual(total["count"]["nothing_to_do"], total["count"]["passages_read"])         # good text is left alone
        negation = total["planted_errors"]["not_out"]
        self.assertGreater(negation["planted"], 0)
        self.assertEqual(negation["planted"], negation["pointed_out"])
        public = (self.base / "public.json").read_text(encoding="utf-8")
        for said in (shown, public):
            for private in ("Zenobia", "Quartzo", "amostras", "quebrado", str(self.base), self.base.name):
                self.assertNotIn(private, said)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.docs.iterdir()})
        report = (self.work / "report.json").read_text(encoding="utf-8")
        self.assertNotIn("Quartzo", report)
        self.assertIn("Quartzo", (self.work / "ids.json").read_text(encoding="utf-8"))

    def test_nothing_is_read_without_consent_and_a_dry_run_only_counts(self):
        self.fill(1)
        self.assertEqual(run("--dir", self.docs, "--work", self.work)[0], 2)
        self.assertFalse(self.work.exists())
        code, shown = run("--dir", self.docs, "--dry-run")
        self.assertEqual((code, json.loads(shown)), (0, {"to_read": {".txt": 1}, "left_out": {}}))

    def test_private_folders_stay_out_of_git_and_apart(self):
        self.fill(1)
        for args in (("--dir", ROOT / "examples", "--work", self.work), ("--dir", self.docs, "--work", ROOT / "build" / "private"),
                     ("--dir", self.docs, "--work", self.docs / "out"), ("--dir", self.docs, "--work", self.base), ("--dir", self.base / "nothing here", "--work", self.work)):
            code, shown = run(*args, "--consent")
            self.assertEqual(code, 2)
            self.assertNotIn(str(self.base), shown)

    def test_few_documents_have_no_public_total(self):
        self.fill(2)
        code, shown = run("--dir", self.docs, "--work", self.work, "--consent", "--export", self.base / "public.json")
        self.assertEqual(code, 2, shown)
        self.assertFalse((self.base / "public.json").exists())

    def test_a_document_that_takes_too_long_stops_alone(self):
        self.fill(1)
        self.assertEqual(pilot.read_all(list(self.docs.iterdir()), timeout=0.01), [{"error": "Timeout"}])

    def test_versions_of_one_work_are_one_family(self):
        one, other = passage(1) + passage(2), " ".join(f"palavra{n}" for n in range(60))
        self.assertEqual(len(set(pilot.families([one, one + " Fim.", other]))), 2)

    @unittest.skipUnless(hasattr(os, "symlink"), "no links here")
    def test_a_link_out_of_the_folder_is_not_followed(self):
        outside = self.base / "fora.txt"
        outside.write_text(passage(1), encoding="utf-8")
        try:
            (self.docs / "atalho.txt").symlink_to(outside)
        except OSError:
            self.skipTest("this account may not create links")
        files, left = pilot.inventory(self.docs.resolve())
        self.assertEqual((files, dict(left)), ([], {"link": 1}))


if __name__ == "__main__":
    unittest.main()
