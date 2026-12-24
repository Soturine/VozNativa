"""v0.26 T3: a quotation is a protected value whatever its length.

``extract`` stopped at 300 characters, so ``compare`` said nothing when a longer quotation changed, and with straight
marks it protected the prose between two quotations. All texts here are invented."""
import unittest

from voznativa.compare import compare
from voznativa.spans import extract

SPEECH = ("os moradores pedem que a obra termine antes das chuvas, porque a rua alaga e as crianças não conseguem chegar "
          "à escola. A prefeitura prometeu 2 respostas, mas o conselho espera desde o começo do ano, e ninguém da "
          "secretaria apareceu nas reuniões do bairro. Queremos uma data, queremos o projeto e queremos saber quem "
          "responde pela demora")
MARKS = ("“”", "«»", '""')


def text(marks, speech=SPEECH, tail="A reunião ocorreu na sede da associação."):
    return f"A líder comunitária afirmou: {marks[0]}{speech}{marks[1]}. {tail}"


def about_quotes(a, b):
    return [i for i in compare(a, b)["issues"] if i.get("type") == "quote"]


class LongQuotation(unittest.TestCase):
    def test_the_speech_is_longer_than_the_old_limit(self):
        self.assertGreater(len(SPEECH), 300)

    def test_a_change_of_words_fails(self):
        changes = {"replaced": ("pedem", "exigem"), "deleted": ("alaga e", "alaga"), "number": ("2 respostas", "3 respostas"),
                   "negation": ("não conseguem", "conseguem")}
        for marks in MARKS:
            for name, (old, new) in changes.items():
                with self.subTest(marks=marks, change=name):
                    report = compare(text(marks), text(marks, SPEECH.replace(old, new)))
                    self.assertEqual(report["status"], "fail")
                    self.assertTrue(about_quotes(text(marks), text(marks, SPEECH.replace(old, new))))

    def test_a_change_of_form_goes_to_review(self):
        after = SPEECH.replace("à escola", "a escola")
        self.assertEqual([i["code"] for i in about_quotes(text("“”"), text("“”", after))], ["quote_form_changed"])

    def test_the_marks_taken_out(self):
        for marks in MARKS:
            with self.subTest(marks=marks):
                self.assertTrue(about_quotes(text(marks), text(marks).replace(marks[0], "").replace(marks[1], "")))

    def test_what_changes_nothing_in_it_raises_nothing(self):
        base = text("“”")
        same = {"glyphs": text('""'), "wrapped": base.replace("porque a rua", "porque\na rua"),
                "the rest": base.replace("A reunião ocorreu na sede", "A reunião foi na sede")}
        for name, after in same.items():
            with self.subTest(name):
                self.assertEqual(about_quotes(base, after), [])
                self.assertNotEqual(compare(base, after)["status"], "fail")


class WhatIsAQuotation(unittest.TestCase):
    def quotes(self, t):
        return [s.text for s in extract(t) if s.type == "quote"]

    def test_the_prose_between_two_straight_quotations_is_not_one(self):
        t = f'Ela disse: "{SPEECH}". Depois lembrou o prazo da obra. "Falta a data", completou.'
        self.assertEqual(self.quotes(t), [f'"{SPEECH}"', '"Falta a data"'])

    def test_an_inch_mark_does_not_protect_half_a_text(self):
        t = 'O monitor de 24" chegou. ' + "A entrega atrasou por causa da chuva forte. " * 9 + "Fim."
        self.assertEqual(self.quotes(t), [])

    def test_a_blank_line_ends_an_unclosed_quotation(self):
        t = f"Ele disse: “{SPEECH}.\n\nO texto segue.\n\nEla disse: “está certo”."
        self.assertEqual(self.quotes(t), ["“está certo”"])


class SameWordsQuotedTwice(unittest.TestCase):
    T = "O cartaz dizia “já é dia”. O jornal imprimiu “ja e dia”. A cidade riu do erro durante a semana inteira."

    def test_an_edit_outside_raises_nothing_about_them(self):
        self.assertEqual(about_quotes(self.T, self.T.replace("a semana inteira", "toda a semana")), [])

    def test_a_form_the_source_does_not_have_is_still_reported(self):
        after = self.T.replace("“já é dia”", "“já e dia”")
        self.assertEqual({i["code"] for i in about_quotes(self.T, after)}, {"quote_form_changed"})

    def test_one_form_lost_to_the_other_is_reported(self):
        after = self.T.replace("“já é dia”", "“ja e dia”")
        self.assertEqual({i["code"] for i in about_quotes(self.T, after)}, {"quote_form_changed"})

    def test_an_extra_copy_in_another_form_is_reported_and_an_equal_one_is_not(self):
        source = "O cartaz dizia “já é dia”. A cidade riu do erro durante a semana inteira."
        for copy, codes in (("“ja e dia”", {"quote_form_changed"}), ("“já é dia”", set())):
            for after in (f"{source} Dizia {copy}.", f"Dizia {copy}. {source}"):
                with self.subTest(after=after):
                    self.assertEqual({i["code"] for i in about_quotes(source, after)} & {"quote_form_changed"}, codes)


if __name__ == "__main__":
    unittest.main()
