"""v0.27 T3: a quotation opened by one kind of mark and closed by another, or that runs over paragraphs, is a quotation.

``spans.quotations`` paired only marks of one kind, so “assim" was no protected value, and the marks left over could
pair the prose between two speeches. All texts here are invented."""
import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose
from voznativa.spans import extract

SPEECH = "a ponte antiga não aguenta 3 caminhões por dia, e a prefeitura já sabe disso"


def quotes(t):
    return [s.text for s in extract(t) if s.type == "quote"]


def about_quotes(a, b):
    return [i for i in compare(a, b)["issues"] if i.get("type") == "quote"]


class MixedMarks(unittest.TestCase):
    FORMS = {"curly, straight": "“{}\"", "straight, curly": "\"{}”", "angle, straight": "«{}\"", "opens twice": "“{}“"}

    def text(self, form, speech=SPEECH):
        return f"O engenheiro avisou: {form.format(speech)}, disse na reunião. O bairro espera a obra."

    def test_it_is_read_from_mark_to_mark(self):
        for name, form in self.FORMS.items():
            with self.subTest(name):
                self.assertEqual(quotes(self.text(form)), [form.format(SPEECH)])

    def test_a_change_inside_it_is_reported(self):
        for name, form in self.FORMS.items():
            for old, new in (("antiga", "velha"), ("3 caminhões", "5 caminhões"), ("não aguenta", "aguenta"), ("dia, e", "dia e")):
                with self.subTest(form=name, change=old):
                    self.assertTrue(about_quotes(self.text(form), self.text(form, SPEECH.replace(old, new))))

    def test_marks_put_right_and_edits_outside_raise_nothing(self):
        for name, form in self.FORMS.items():
            source = self.text(form)
            for after in (source, self.text("“{}”"), source.replace("na reunião", "ontem"), source.replace("espera", "aguarda")):
                with self.subTest(form=name, after=after):
                    self.assertEqual(about_quotes(source, after), [])

    def test_two_speeches_and_the_prose_between_them(self):
        t = "“A escola fechou cedo\", contou. \"E ninguém avisou os pais”, completou a diretora."
        self.assertEqual(quotes(t), ["“A escola fechou cedo\"", "\"E ninguém avisou os pais”"])
        self.assertEqual(about_quotes(t, t.replace("contou", "lembrou")), [])

    def test_a_slip_inside_it_is_not_fixed(self):
        found = [d for d in diagnose("O vizinho escreveu: “a gente gosta de de lá\", e foi embora.")["diagnostics"]
                 if d["type"] in ("repeated_word", "repetition")]
        self.assertTrue(found)
        self.assertEqual({d["action"] for d in found}, {"suggest"})


class AcrossParagraphs(unittest.TestCase):
    PARTS = ("A ponte antiga não aguenta 3 caminhões por dia, e a prefeitura já sabe disso.",
             "Quem mora do outro lado espera a obra desde março.")
    FORMS = {"opens again": "“{}\n\n“{}”", "opens once": "“{}\n\n{}”", "angle": "«{}\n\n«{}»", "straight": "\"{}\n\n\"{}\"",
             "straight once": "\"{}\n\n{}\""}

    def text(self, form, *parts):
        return f"O engenheiro avisou:\n\n{form.format(*(parts or self.PARTS))}, disse na reunião.\n\nO bairro “velho” espera."

    def test_it_is_one_quotation(self):
        for name, form in self.FORMS.items():
            with self.subTest(name):
                self.assertEqual(quotes(self.text(form)), [form.format(*self.PARTS), "“velho”"])

    def test_a_change_inside_either_paragraph_is_reported(self):
        for name, form in self.FORMS.items():
            source = self.text(form)
            for old, new in (("antiga", "velha"), ("não aguenta", "aguenta"), ("dia, e", "dia e"), ("a obra", "o prazo")):
                with self.subTest(form=name, change=old):
                    self.assertTrue(about_quotes(source, source.replace(old, new)))

    def test_joining_its_paragraphs_and_edits_outside_raise_nothing(self):
        for name, form in self.FORMS.items():
            source, mark = self.text(form), form[0]
            joined = source.replace("disso.\n\n" + mark, "disso. ").replace("disso.\n\n", "disso. ")
            for after in (source, joined, source.replace("na reunião", "ontem")):
                with self.subTest(form=name, after=after):
                    self.assertEqual(about_quotes(source, after), [])
            self.assertEqual(about_quotes(joined, source), [])

    def test_three_paragraphs_and_a_quotation_inside(self):
        t = "“A obra parou.\n\n“O fiscal pediu \"calma\" a todos.\n\n“Ninguém voltou”, contou ela."
        self.assertEqual(quotes(t), ["“A obra parou.\n\n“O fiscal pediu \"calma\" a todos.\n\n“Ninguém voltou”"])

    def test_a_forgotten_mark_joins_nothing(self):
        for t in ("“A obra atrasou, disse o chefe.\n\n“Ninguém avisou”, contou a vizinha.",
                  "“A obra atrasou.\n\nO fiscal foi embora, afirmou o chefe.\n\n“Ninguém avisou”, contou a vizinha.",
                  "“A obra atrasou.\n\nO fiscal pediu “calma” e saiu.",
                  "“A obra atrasou.\n\nA prefeitura mudou o prazo duas vezes.\n\n“Ninguém avisou”, contou a vizinha.",
                  "“A obra atrasou.\n\n“O prazo mudou.\n\nA prefeitura não respondeu.\n\n“Ninguém avisou”, contou a vizinha.",
                  "“A obra atrasou.\n\nNinguém voltou."):
            with self.subTest(t):
                self.assertEqual([q for q in quotes(t) if "\n" in q], [])


class StraightInsideStraight(unittest.TestCase):
    """The second conference case: the inner mark took the place of the outer one, and PROOFREAD changed the speech."""
    TEXTS = ("\"A rua vive sob um \"risco muito alto de queda\", que é o pior da lista do município\", avisou a engenheira. O bairro espera.",
             "A engenheira avisou: \"ninguém está nos \"ouvindo de verdade\". A rua antiga não aguenta 3 caminhões por dia\". O bairro espera.",
             "Disse \"a rua \"velha\" e a \"nova\" vão fechar\", e saiu.")

    def test_the_outer_quotation_is_protected(self):
        for t, start, end in zip(self.TEXTS, ("\"A rua", "\"ninguém", "\"a rua"), ("município\"", "por dia\"", "fechar\"")):
            with self.subTest(t):
                self.assertEqual([(q.startswith(start), q.endswith(end)) for q in quotes(t)], [(True, True)])

    def test_proofread_does_not_touch_it(self):
        for slip in (self.TEXTS[0].replace("vive", "vive vive"), self.TEXTS[1].replace("rua antiga", "rua rua antiga")):
            with self.subTest(slip):
                found = [d["action"] for d in diagnose(slip)["diagnostics"] if d["type"] in ("repeated_word", "repetition")]
                self.assertEqual(found, ["suggest"])

    def test_a_change_after_the_inner_one_is_reported(self):
        self.assertTrue(about_quotes(self.TEXTS[0], self.TEXTS[0].replace("pior", "melhor")))
        self.assertTrue(about_quotes(self.TEXTS[1], self.TEXTS[1].replace("não aguenta", "aguenta")))
        self.assertEqual(about_quotes(self.TEXTS[0], self.TEXTS[0].replace("O bairro", "A vila")), [])

    def test_prose_that_says_who_spoke_the_inner_one_does_not_end_the_outer(self):
        t = "\"A placa ataca onde dói. \"Quem vai pagar a ponte?\", pergunta. Mais de 20 vizinhos saíram\", escreveu o jornal."
        self.assertEqual([(q[:8], q[-7:]) for q in quotes(t)], [("\"A placa", "saíram\"")])

    def test_a_forgotten_mark_still_protects_only_what_is_quoted(self):
        t = "\"A obra atrasou, disse o chefe. O bairro \"velho\" espera\", e a rua fechou."
        self.assertEqual(quotes(t), ["\"velho\""])


class WhatDoesNotChange(unittest.TestCase):
    def test_marks_that_pair_are_read_as_before(self):
        cases = {"O cartaz dizia “leve o \"kit\" completo” na porta.": ["“leve o \"kit\" completo”"],
                 "O cartaz dizia \"leve o “kit” completo\" na porta.": ["\"leve o “kit” completo\""],
                 "Falou \"um\", depois \"dois\" e “três”.": ["\"um\"", "\"dois\"", "“três”"]}
        for t, expected in cases.items():
            with self.subTest(t):
                self.assertEqual(quotes(t), expected)

    def test_an_inch_mark_closes_nothing(self):
        self.assertEqual(quotes("Ela pediu “uma tela de 24\" para a sala” e saiu."), ["“uma tela de 24\" para a sala”"])
        self.assertEqual(quotes("A tela de 24\" chegou com o cabo “certo” na caixa."), ["“certo”"])

    def test_a_forgotten_mark_protects_nothing(self):
        for t in ("“A obra atrasou, disse o chefe. Depois todos foram embora.",
                  "“A obra atrasou, disse o chefe. O fiscal respondeu “ainda não” e saiu."):
            with self.subTest(t):
                self.assertEqual([q for q in quotes(t) if "atrasou" in q], [])

    def test_a_quotation_inside_another_that_shares_its_last_mark(self):
        t = "O médico pediu “calma antes de falar em uma “nova onda”, segundo a nota."
        self.assertEqual(quotes(t), ["“calma antes de falar em uma “nova onda”"])

    def test_verse_that_opens_again_at_each_line(self):
        t = "O velho cantou:\n«Quem vem da serra traz frio,\n«Quem vem do mar traz sal.»\nE calou-se."
        self.assertEqual(quotes(t), ["«Quem vem da serra traz frio,\n«Quem vem do mar traz sal.»"])

    def test_a_forgotten_straight_mark_takes_nothing_from_the_others(self):
        t = "Ela citou \"três problemas da obra e saiu. O bairro é \"remoto e pobre\", mas não \"esquecido\"."
        self.assertEqual(quotes(t), ["\"remoto e pobre\"", "\"esquecido\""])

    def test_a_quotation_that_starts_with_a_dot(self):
        self.assertEqual(quotes("O domínio \".com.br\" subiu, e o “.org\" caiu."), ["\".com.br\"", "“.org\""])


if __name__ == "__main__":
    unittest.main()
