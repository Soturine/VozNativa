"""v0.28 T3: a quotation that opens in a paragraph and closes in a later one is one quotation; a mark somebody forgot to
close is not. The v0.27 rule joined "... mencionou a nota. / “A companhia ...”". All texts here are invented."""
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.compare import compare  # noqa: E402
from voznativa.diagnose import diagnose, proofread  # noqa: E402
from voznativa.spans import extract, quotations  # noqa: E402

PARTS = ("A ponte antiga não aguenta 3 caminhões por dia, e a prefeitura já sabe disso.",
         "Quem mora do outro lado espera a obra desde março.")
FORMS = {"opens again": "“{}\n\n“{}”", "opens once": "“{}\n\n{}”", "angle": "«{}\n\n«{}»", "straight": "\"{}\n\n\"{}\"",
         "straight once": "\"{}\n\n{}\""}


def quotes(text):
    return [s.text for s in extract(text) if s.type == "quote"]


def about_quotes(source, output):
    return [i["code"] for i in compare(source, output)["issues"] if i.get("type") == "quote" or i["code"].startswith("quote")]


def text(form):
    return f"O engenheiro avisou:\n\n{form.format(*PARTS)}, disse na reunião.\n\nO bairro “velho” espera."


class AcrossParagraphs(unittest.TestCase):
    def test_it_is_one_quotation(self):
        for name, form in FORMS.items():
            with self.subTest(name):
                self.assertEqual(quotes(text(form)), [form.format(*PARTS), "“velho”"])

    def test_a_change_inside_either_paragraph_is_reported(self):
        for name, form in FORMS.items():
            source = text(form)
            for old, new in (("antiga", "velha"), ("não aguenta", "aguenta"), ("dia, e", "dia e"), ("a obra", "o prazo")):
                with self.subTest(form=name, change=old):
                    self.assertTrue(about_quotes(source, source.replace(old, new)))

    def test_joining_its_paragraphs_and_edits_outside_raise_nothing(self):
        for name, form in FORMS.items():
            source, mark = text(form), form[0]
            joined = source.replace("disso.\n\n" + mark, "disso. ").replace("disso.\n\n", "disso. ")
            for after in (source, joined, source.replace("na reunião", "ontem")):
                with self.subTest(form=name, after=after):
                    self.assertEqual(about_quotes(source, after), [])
            self.assertEqual(about_quotes(joined, source), [])

    def test_a_slip_inside_it_is_not_fixed(self):
        for name, form in FORMS.items():
            slip = text(form).replace("espera a obra", "espera espera a obra")
            with self.subTest(name):
                self.assertIn("espera espera a obra", proofread(slip, diagnose(slip), "PROOFREAD")["text"])

    def test_three_paragraphs_and_a_quotation_inside(self):
        t = "“A obra parou.\n\n“O fiscal pediu \"calma\" a todos.\n\n“Ninguém voltou”, contou ela."
        self.assertEqual(quotes(t), ["“A obra parou.\n\n“O fiscal pediu \"calma\" a todos.\n\n“Ninguém voltou”"])


class AnOpeningMarkAtTheEndOfTheLine(unittest.TestCase):
    """Nothing follows it, so it closes, whatever its design ("... a candidatura. “")."""

    def test_it_closes(self):
        t = "Ela disse: “é bom seguir na obra. “\n\n“Esta rua mostra que não estarei só”, disse a prefeita."
        self.assertEqual(quotes(t), ["“é bom seguir na obra. “", "“Esta rua mostra que não estarei só”"])

    def test_alone_in_its_line_it_still_opens(self):
        self.assertEqual(quotes("“\n\nNo início, a rua era de terra”, contou ela."), ["“\n\nNo início, a rua era de terra”"])


class AForgottenMark(unittest.TestCase):
    CASES = {
        "attribution after a comma": "“A obra atrasou, disse o chefe.\n\n“Ninguém avisou”, contou a vizinha.",
        "attribution without a comma": "“A obra atrasou por causa da chuva mencionou a nota. O prazo mudou.\n\n“A empresa segue no local”, "
                                       "diz o texto.",
        "the name before the verb": "“A obra atrasou. Quem paga? Nogueira disse ao jornal.\n\n“Ninguém avisou”, contou a vizinha.",
        "prose in the next paragraph": "“A obra atrasou.\n\nO fiscal foi embora, afirmou o chefe.\n\n“Ninguém avisou”, contou a vizinha.",
        "prose without attribution": "“A obra atrasou.\n\nA prefeitura mudou o prazo duas vezes.\n\n“Ninguém avisou”, contou ela.",
        "another quotation": "“A obra atrasou.\n\nO fiscal pediu “calma” e saiu.",
        "only one opens again": "“A obra atrasou.\n\n“O prazo mudou.\n\nA prefeitura não respondeu.\n\n“Ninguém avisou”, contou ela.",
        "two apostrophes open the next one": "“A obra atrasou.\n\nEm resposta, o fiscal escreveu:‘‘Ninguém avisou a rua”.",
        "nothing closes": "“A obra atrasou.\n\nNinguém voltou.",
    }

    def test_it_joins_nothing(self):
        for name, t in self.CASES.items():
            with self.subTest(name):
                self.assertEqual([q for q in quotes(t) if "\n" in q], [])


class LongDocuments(unittest.TestCase):
    def test_many_paragraphs_that_open_and_never_close_are_read_once(self):
        t = "“A ponte não aguenta mais.\n\n“O prazo mudou de novo.\n\n" * 1500
        start = time.perf_counter()
        self.assertEqual(quotations(t), [])
        self.assertLess(time.perf_counter() - start, 5)

    def test_a_habit_that_breaks_is_decided_again_from_its_last_paragraph(self):
        t = "“A ponte caiu.\n\n“O prazo mudou.\n\nNinguém avisou a rua”, contou ela."
        self.assertEqual(quotes(t), ["“O prazo mudou.\n\nNinguém avisou a rua”"])


if __name__ == "__main__":
    unittest.main()
