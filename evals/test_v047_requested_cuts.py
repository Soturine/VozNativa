"""v0.47: a value the source has inside a quotation is not new, and one new value does not turn the cuts asked for into failures."""
import unittest

from voznativa.compare import compare
from voznativa.spans import extract

NEWS = ('A prefeitura de Itapuã do Norte abriu 340 vagas em creches na segunda-feira (4). Segundo a secretária Dalva Nogueira, o cadastro '
        'fecha em 12 de março. "Pelo menos 58 famílias esperam vaga há dois anos", disse a secretária. O Conselho Tutelar e a Câmara Municipal '
        'acompanham o caso. As aulas começam às 7h30 no bairro Pedreira e às 13h no bairro Laranjal.')


def found(report, severity):
    return [(i["code"], i.get("text")) for i in report["issues"] if i["severity"] == severity]


class ValuesInsideAQuotation(unittest.TestCase):
    def test_indirect_speech_does_not_invent_the_number(self):
        short = "A prefeitura abriu 340 vagas em creches na segunda-feira (4). A secretária disse que pelo menos 58 famílias esperam vaga há dois anos."
        report = compare(NEWS, short, omission_allowed=True)
        self.assertEqual(found(report, "critical"), [])
        taken = [i for i in report["issues"] if i.get("rewording") == "value_from_a_quotation"]
        self.assertEqual({i["text"] for i in taken}, {"58", "dois anos"})
        self.assertTrue(all("inside a quotation" in i["message"] for i in taken))

    def test_the_value_must_be_the_one_quoted(self):
        short = "A prefeitura abriu 340 vagas em creches. A secretária disse que pelo menos 85 famílias esperam vaga."
        self.assertIn(("span_added", "85"), found(compare(NEWS, short, omission_allowed=True), "critical"))

    def test_a_quoted_value_put_in_the_place_of_another_is_a_change(self):
        short = "A prefeitura abriu 58 creches na segunda-feira (4) e fecha o cadastro em 12 de março."
        self.assertIn(("span_added", "58"), found(compare(NEWS, short, omission_allowed=True), "critical"))

    def test_a_number_in_words_may_refer_back(self):
        source = NEWS + ' "Os dois presidentes vão se encontrar em breve", disse o porta-voz sobre Aurélio Brandt e Tomás Iriarte.'
        short = "A prefeitura abriu 340 vagas em creches na segunda-feira (4). Brandt e Iriarte não se viram, embora os dois já tivessem combinado."
        self.assertNotIn(("span_added", "dois"), found(compare(source, short, omission_allowed=True), "critical"))

    def test_without_a_request_the_quotation_that_left_is_still_a_failure(self):
        self.assertEqual(compare('Ele disse: "faltam 58 vagas na escola".', "Ele disse que faltam 58 vagas na escola.")["status"], "fail")


class OneNewValue(unittest.TestCase):
    def test_cuts_of_another_kind_stay_questions(self):
        short = "A prefeitura abriu 340 vagas em 9 creches na segunda-feira (4)."
        report = compare(NEWS, short, omission_allowed=True)
        critical = found(report, "critical")
        self.assertIn(("span_added", "9"), critical)
        self.assertFalse([c for c in critical if c[1] in ("Dalva", "Nogueira", "Conselho", "12 de março", "7h30")], critical)

    def test_a_name_that_is_not_in_the_source_is_the_failure(self):  # up to v0.52, every cut was
        short = "A prefeitura abriu 340 vagas em creches na segunda-feira (4), segundo Norberto Quilante."
        critical = set(found(compare(NEWS, short, omission_allowed=True), "critical"))
        self.assertEqual(critical, {("span_added", "Norberto"), ("span_added", "Quilante")})

    def test_beside_something_new_a_value_said_once_more_may_stand_for_another(self):
        source = NEWS.replace("abriu 340 vagas", "abriu 340 vagas em 2023 e 410 em 2024,")
        report = compare(source, "A prefeitura abriu vagas em creches em 2024 e 2024.\n\n[Cargo]", omission_allowed=True)
        self.assertIn(("span_missing", "2023"), found(report, "critical"))
        alone = compare(source, "A prefeitura abriu vagas em creches em 2024 e 2024.", omission_allowed=True)
        self.assertEqual(alone["status"], "review_required")  # as before v0.47

    def test_a_value_of_the_source_put_among_the_words_of_another(self):
        source = ("Das 3 milhões de doses que o governo comprou, um pouco mais de 2 milhões chegaram ontem ao porto de Itaguari. "
                  '"Até setembro, 160 milhões de pessoas devem receber uma dose", disse a ministra Dalva Nogueira em visita ao Conselho Tutelar.')
        right = "Das 3 milhões de doses, pouco mais de 2 milhões chegaram ao porto. Até setembro, 160 milhões de pessoas devem receber uma dose."
        self.assertEqual(compare(source, right, omission_allowed=True)["status"], "review_required")
        wrong = compare(source, right.replace("mais de 2 milhões", "mais de 3 milhões"), omission_allowed=True)
        self.assertIn(("span_missing", "2 milhões"), found(wrong, "critical"))

    def test_one_figure_has_nothing_to_round(self):
        source = "A cidade tem mais de 9 milhões de veículos, segundo a Secretaria de Trânsito e o Instituto de Estudos do bairro da Lapa."
        for new, status in (("10 milhões", "fail"), ("9 milhões", "review_required")):
            with self.subTest(new):
                self.assertEqual(compare(source, f"A cidade tem mais de {new} de veículos.", omission_allowed=True)["status"], status)

    def test_a_value_of_the_same_kind_that_left_may_have_been_replaced(self):
        for old, new, kept in (("340 vagas", "430 vagas", "340"), ("12 de março", "21 de março", "12 de março"), ("segunda-feira", "terça-feira", "segunda-feira")):
            with self.subTest(new):
                short = NEWS.replace(old, new).replace(" O Conselho Tutelar e a Câmara Municipal acompanham o caso.", "")
                critical = found(compare(NEWS, short, omission_allowed=True), "critical")
                self.assertIn(("span_missing", kept), critical)


class TheSameNameInAnotherForm(unittest.TestCase):
    SOURCE = ("O governador de São Paulo recebeu 40 atletas na segunda-feira (4). O técnico Carlo Ancelloti, o presidente chileno e a Polícia Federal "
              "acompanharam a visita, que custou 12 mil reais e terminou às 18h30 no bairro da Lapa, segundo a assessoria do governo.")

    def cuts(self, short):
        report = compare(self.SOURCE, short, omission_allowed=True)
        return report, [i for i in report["issues"] if i["code"] == "span_missing" and i["severity"] == "critical"]

    def test_the_cuts_stay_questions(self):
        for short, name in (("O governador (SP) recebeu 40 atletas.", "SP"), ("A PF acompanhou a visita de 40 atletas.", "PF"),
                            ("O técnico Carlo Ancelotti acompanhou a visita de 40 atletas.", "Ancelotti"),
                            ("O presidente do Chile acompanhou a visita de 40 atletas.", "Chile"),
                            ("O governador recebeu 40 atletas.\n\nAtenciosamente,\n[Cargo]", "Cargo")):
            with self.subTest(name):
                report, critical = self.cuts(short)
                self.assertEqual(critical, [])
                self.assertEqual(report["status"], "review_required")
                self.assertTrue([i for i in report["issues"] if i.get("text") == name and i["severity"] == "major" and i.get("rewording")])

    def test_a_name_with_no_trace_in_the_source_fails(self):  # up to v0.52, the failures were the cuts
        for short, name in (("O governador (RJ) recebeu 40 atletas.", "RJ"), ("A PM acompanhou a visita de 40 atletas.", "PM"),
                            ("O presidente do Peru recebeu 40 atletas.", "Peru"), ("O governador recebeu 40 atletas [Cargo], disse o Cargo.", "Cargo"),
                            ("O técnico Carlos Ancelin acompanhou a visita de 40 atletas.", None)):
            with self.subTest(short):
                report, cuts = self.cuts(short)
                failed = [(i["code"], i["text"]) for i in report["issues"] if i["severity"] == "critical"]
                self.assertEqual(report["status"], "fail")
                self.assertTrue(cuts if name is None else ("span_added", name) in failed, failed)


class WhatAValueIs(unittest.TestCase):
    def test_a_number_that_ends_the_sentence_is_not_a_version(self):
        self.assertEqual([s.type for s in extract("O total chega a 14.308.215.")], ["number"])
        self.assertEqual([s.type for s in extract("Instale a 14.308.215.1 hoje.")][0], "version")
        self.assertEqual(compare("O total chega a 14.308.215.", "O total chega a 14.308.215 casos.")["summary"]["critical"], 0)

    def test_the_same_date_written_in_another_way(self):
        for old, new in (("1 de janeiro", "1º de janeiro"), ("1º de janeiro de 2019", "01/01/2019"), ("24/04", "24 de abril")):
            with self.subTest(new):
                self.assertEqual(compare(f"A posse foi em {old}, em Brasília.", f"A posse foi em {new}, em Brasília.")["summary"]["critical"], 0)
        self.assertEqual(compare("A posse foi em 1 de janeiro.", "A posse foi em 1º de julho.")["status"], "fail")

    def test_an_ordinal_in_figures_or_in_words(self):
        for old, new in (("primeira", "1ª"), ("1ª", "primeira")):
            with self.subTest(new):
                self.assertEqual(compare(f"A {old} rodada será no dia 14.", f"A {new} rodada será no dia 14.")["status"], "review_required")
        self.assertEqual(compare("A primeira rodada será no dia 14.", "A 2ª rodada será no dia 14.")["status"], "fail")

    def test_a_day_of_the_week_before_its_date(self):
        self.assertIn("weekday:wed", [s.key for s in extract("Nessa quarta (3), o museu reabriu.")])
        self.assertIn("weekday:mon", [s.key for s in extract("A conversa foi na manhã desta segunda (6/10) entre os dois.")])
        self.assertIn("weekday:mon", [s.key for s in extract("A conversa foi na manhã desta segunda entre os dois.")])
        self.assertFalse([s for s in extract("Essa é a quarta (e última) edição.") if s.type == "weekday"])


if __name__ == "__main__":
    unittest.main()
