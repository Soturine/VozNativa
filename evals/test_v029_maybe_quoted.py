"""v0.29 T3: inside a passage that may be a quotation that runs over paragraphs, a formal error is suggested and never fixed.
``compare`` does not protect such a passage. All texts here are invented."""
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.compare import compare  # noqa: E402
from voznativa.diagnose import diagnose, proofread  # noqa: E402
from voznativa.spans import across_paragraphs  # noqa: E402

PARTS = ("A ponte antiga não aguenta 3 caminhões por dia, e a prefeitura já sabe disso.",
         "Quem mora do outro lado espera a obra desde março.", "O prazo mudou duas vezes.")
FORMS = {"opens again": "“{}\n\n“{}\n\n“{}”", "opens once": "“{}\n\n{}\n\n{}”", "some open again": "“{}\n\n{}\n\n“{}”",
         "angle": "«{}\n\n«{}\n\n«{}»", "straight": "\"{}\n\n\"{}\n\n\"{}\"", "straight once": "\"{}\n\n{}\n\n{}\"",
         "mixed": "“{}\n\n{}\n\n{}\"", "a quotation inside": "“{}\n\n{} O fiscal pediu «calma».\n\n{}”"}


def fixed(text):
    return proofread(text, diagnose(text), "PROOFREAD")["text"]


def around(passage):
    return f"O engenheiro avisou:\n\n{passage}, disse na reunião.\n\nO bairro espera."


class InsideIt(unittest.TestCase):
    def test_a_slip_in_any_paragraph_stays_and_is_suggested(self):
        for name, form in FORMS.items():
            for n in range(3):
                parts = list(PARTS)
                word = ("prefeitura", "obra", "prazo")[n]
                parts[n] = parts[n].replace(word, f"{word} à partir de ontem")
                text = around(form.format(*parts))
                with self.subTest(form=name, paragraph=n):
                    self.assertEqual(fixed(text), text)
                    self.assertEqual(["suggest"], [d["action"] for d in diagnose(text)["diagnostics"] if d["type"] == "crase"])

    def test_a_slip_before_or_after_it_is_fixed(self):
        clean = around(FORMS["opens again"].format(*PARTS))
        for old in ("O engenheiro", "na reunião", "bairro"):
            with self.subTest(old):
                self.assertEqual(fixed(clean.replace(old, f"{old} à partir de ontem")), clean.replace(old, f"{old} a partir de ontem"))

    def test_after_a_forgotten_mark_it_also_holds_back(self):
        text = "“A obra atrasou, voltou à dizer o chefe.\n\n“Ninguém avisou”, contou a vizinha."
        self.assertEqual(fixed(text), text)


class OutsideIt(unittest.TestCase):
    def test_a_mark_nobody_closes_holds_nothing(self):
        self.assertEqual(across_paragraphs("“A obra atrasou.\n\nO chefe saiu.\n\nNinguém voltou."), [])
        self.assertEqual(fixed("“A obra atrasou.\n\nO chefe voltou à sair."), "“A obra atrasou.\n\nO chefe voltou a sair.")

    def test_quotations_that_close_in_their_paragraph_are_not_it(self):
        self.assertEqual(across_paragraphs("“A obra atrasou”, disse.\n\nO “velho” prazo.\n\n\"Ninguém\" avisou."), [])

    def test_a_text_that_is_all_one_quotation_is_the_text_to_review(self):
        text = FORMS["opens once"].format(*PARTS)
        self.assertEqual(fixed(text.replace("obra", "obra à partir de ontem")), text.replace("obra", "obra a partir de ontem"))


class CompareDoesNotProtectIt(unittest.TestCase):
    def test_the_passage_is_not_a_protected_value(self):
        """v0.39: a change in it is now a question (``maybe_quotation_changed``), still not a lost value."""
        clean = around(FORMS["opens once"].format(*PARTS))
        report = compare(clean, clean.replace("duas vezes", "de novo"))
        self.assertEqual({(i["code"], i["severity"]) for i in report["issues"] if i.get("type") == "quote"},
                         {("maybe_quotation_changed", "major")})


class LongDocuments(unittest.TestCase):
    def test_it_is_read_once(self):
        text = "“A ponte não aguenta mais.\n\nO prazo mudou de novo.\n\n" * 3000
        start = time.perf_counter()
        across_paragraphs(text)
        self.assertLess(time.perf_counter() - start, 5)


if __name__ == "__main__":
    unittest.main()
