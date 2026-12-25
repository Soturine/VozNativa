"""v0.25 T3: a quotation is not corrected, and a French or English passage is not read with Portuguese grammar.

The Skill promises that quotations do not change and ``compare`` reports it when they do, but the auto-fix of
``diagnose`` changed them, in any language. All texts here are invented."""
import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread
from voznativa.ptbr import foreign_passages, language_of


def found(text, kind=None):
    return [d for d in diagnose(text)["diagnostics"]
            if d["class"] in ("formal_error", "possible_contextual_error") and kind in (None, d["type"])]


def fixed(text):
    return proofread(text, diagnose(text), "PROOFREAD")["text"]


class QuotationIsNotCorrected(unittest.TestCase):
    CASES = [
        ("crase", "A diretora disse: “Os alunos voltaram à estudar cedo”. O prédio segue fechado."),
        ("crase", "A diretora disse: \"Os alunos voltaram à estudar cedo\". O prédio segue fechado."),
        ("crase", "A diretora disse: «Os alunos voltaram à estudar cedo». O prédio segue fechado."),
        ("crase", "O aviso dizia “a porta fica aberta à partir das oito” desde ontem."),
        ("daqui_ha", "O gerente respondeu: “A obra termina daqui há dois meses”. Ninguém acreditou."),
        ("crase", "O relatório cita a ata:\n\n> Os alunos voltaram à estudar cedo.\n\nA ata é de maio."),
    ]

    def test_the_slip_is_still_named_as_a_suggestion(self):
        for kind, text in self.CASES:
            with self.subTest(text=text):
                hits = found(text, kind)
                self.assertEqual([(d["action"], d["status"]) for d in hits], [("suggest", "CONTEXT_DEPENDENT")])
                self.assertIn("quotation", hits[0]["message"])

    def test_proofread_leaves_the_text_as_it_is(self):
        for _, text in self.CASES:
            with self.subTest(text=text):
                self.assertEqual(fixed(text), text)

    def test_a_long_quotation_is_a_quotation_too(self):
        # development sets: the pattern ``compare`` uses stops at 300 characters, and spoken quotations are often longer
        speech = "Os alunos voltaram à estudar cedo, " + "e as famílias seguem esperando a obra do telhado, " * 8 + "sem prazo"
        for opening, closing in ("“”", "«»", '""'):
            text = f"A diretora disse: {opening}{speech}{closing}. O prédio segue fechado."
            with self.subTest(opening=opening):
                self.assertGreater(len(speech), 300)
                self.assertEqual([d["action"] for d in found(text, "crase")], ["suggest"])
                self.assertEqual(fixed(text), text)

    def test_an_inch_mark_does_not_open_a_quotation(self):
        text = 'O monitor de 24" chegou. ' + "A entrega atrasou por causa da chuva forte. " * 8 + "Voltamos à estudar o prazo."
        self.assertEqual([d["action"] for d in found(text, "crase")], ["auto_fix"])

    def test_a_blank_line_ends_an_unclosed_quotation(self):
        text = "Ele disse: “A obra atrasou.\n\nVoltamos à estudar o prazo.\n\nEla disse: “Está certo”."
        self.assertEqual([d["action"] for d in found(text, "crase")], ["auto_fix"])

    def test_a_slip_in_the_quotation_no_longer_costs_the_fix_outside_it(self):
        text = "Os moradores voltaram à pedir obras. A diretora disse: “a porta abre à partir das oito”."
        after = fixed(text)
        self.assertEqual(after, "Os moradores voltaram a pedir obras. A diretora disse: “a porta abre à partir das oito”.")
        self.assertNotEqual(compare(text, after)["status"], "fail")

    def test_the_fix_outside_a_quotation_is_unchanged(self):
        text = "Os alunos voltaram à estudar cedo. A diretora disse: “A escola abriu”."
        self.assertEqual([d["action"] for d in found(text, "crase")], ["auto_fix"])
        self.assertEqual(fixed(text), text.replace("à estudar", "a estudar"))

    def test_a_text_that_is_all_between_quotation_marks_is_the_text_to_review(self):
        text = "“Os alunos voltaram à estudar cedo.”"
        self.assertEqual([d["action"] for d in found(text, "crase")], ["auto_fix"])


class ForeignPassage(unittest.TestCase):
    FOREIGN = [
        "O autor escreve: “J’ai tendance à regarder mon travail comme un métier”. A frase resume o livro.",
        "O prefácio começa assim. J'ai tendance à regarder mon travail comme un métier. Depois vem o texto.",
        "O cartaz trazia “nous nous aimons dans les rues” em letras grandes.",
        "A placa dizia “c'est à prendre ou à laisser” e nada mais.",
        "O manual traz “it was as good as the one that that man had” logo na capa.",
        "A nota final é esta. The results were as good as those of the first trial. O resto segue em português.",
    ]
    PORTUGUESE = [
        "Os alunos voltaram à estudar cedo.",
        "A banda tocou Les Feuilles Mortes, e o público voltou à cantar.",
        "O grupo The Who voltou à tocar em Londres.",
        "Pierre et Marie voltaram à trabalhar no laboratório.",
        "Ele leu “Le Monde” e voltou à dormir.",
        "O artigo “The End of the Affair” voltou à circular no país.",
        "O senador do partido do governo voltou à discursar.",
        "Rua do Mercado, Rua do Porto; elle voltou à morar ali, c'est la vie.",
    ]

    def test_no_portuguese_grammar_inside_it(self):
        for text in self.FOREIGN:
            with self.subTest(text=text):
                self.assertEqual(len(foreign_passages(text)), 1)
                self.assertEqual(found(text), [])
                self.assertEqual(fixed(text), text)

    def test_a_foreign_name_does_not_make_a_portuguese_sentence_foreign(self):
        for text in self.PORTUGUESE:
            with self.subTest(text=text):
                self.assertEqual(len(found(text, "crase")), 1, foreign_passages(text))

    def test_a_portuguese_text_with_many_do_is_not_english(self):
        text = "Obra do telhado, porta do prédio, chave do portão, muro do pátio, banco do jardim, " \
               "cano do banheiro, vidro do teto, piso do salão. Voltamos à pintar."
        self.assertNotEqual(language_of(text)["value"], "en")
        self.assertEqual(len(found(text, "crase")), 1)

    def test_positions_and_language(self):
        text = "O autor escreve: “J’ai tendance à regarder mon travail comme un métier”. A frase resume o livro."
        passage, = foreign_passages(text)
        self.assertEqual(passage["language"], "fr")
        self.assertIn("tendance", text[passage["start"]:passage["end"]])
        self.assertNotIn("resume", text[passage["start"]:passage["end"]])

    def test_short_or_portuguese_text_has_none(self):
        for text in ("", "“Vamos à luta.”", "Deixe a porta aberta.", "prêt-à-porter", "“déjà vu”"):
            with self.subTest(text=text):
                self.assertEqual(foreign_passages(text), [])


if __name__ == "__main__":
    unittest.main()
