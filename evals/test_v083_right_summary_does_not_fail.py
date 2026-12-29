"""v0.83: what made a right summary fail: a label in bold read as a new name, "hoje" for "atualmente", "o caso" read as a condition."""
import unittest

from voznativa.compare import compare
from voznativa.plain import page

SOURCE = ("A biblioteca do bairro abriu em 2011 com doze voluntários. Atualmente, ela empresta livros a três escolas da região. "
          "Os voluntários separam os livros doados e consertam as capas rasgadas.")


def critical(source: str, text: str, short: bool = True) -> list[str]:
    return [f"{i['code']} {i.get('text')}" for i in compare(source, text, omission_allowed=short)["issues"] if i["severity"] == "critical"]


class LabelsInBold(unittest.TestCase):
    def test_a_label_is_no_new_name(self):
        for text in ("**Assunto:** biblioteca do bairro\n\n**Quando:** abriu em 2011, com doze voluntários.",
                     "- **Início**: a biblioteca do bairro abriu em 2011.\n- **Trabalho**: os voluntários separam os livros doados.",
                     "**AVISO – BIBLIOTECA**\n\nA biblioteca do bairro abriu em 2011. **Quem ajuda:** doze voluntários.",
                     "A biblioteca do bairro abriu em 2011. __Trabalho:__ os voluntários separam os livros doados."):
            self.assertEqual(critical(SOURCE, text), [], text)

    def test_a_name_inside_the_sentence_still_counts(self):
        self.assertTrue(critical(SOURCE, "**Resumo:** a biblioteca do bairro abriu em 2011, segundo **Marcelo**, com doze voluntários."))


class Hoje(unittest.TestCase):
    def test_hoje_for_atualmente(self):
        self.assertEqual(critical(SOURCE, "Hoje, a biblioteca empresta livros a três escolas da região."), [])
        self.assertEqual(critical(SOURCE, SOURCE.replace("Atualmente", "Hoje"), short=False), [])
        self.assertEqual(critical(SOURCE.replace("Atualmente", "Hoje"), SOURCE, short=False), [])

    def test_hoje_for_a_day_or_for_nothing_still_fails(self):
        source = "A reunião dos moradores será na sexta-feira, na sala da associação. Atualmente, a associação tem quarenta sócios."
        self.assertTrue(critical(source, "A reunião dos moradores será hoje, na sala da associação."))
        self.assertTrue(critical("A reunião dos moradores será na sala da associação.", "A reunião dos moradores será hoje, na sala da associação."))
        self.assertTrue(critical("O atual síndico marcou a reunião dos moradores para sexta-feira.", "O síndico marcou a reunião dos moradores para hoje."))

    def test_o_atual_is_a_question(self):
        found = [i for i in compare("O contrato atual da biblioteca vale para três escolas da região.", "O contrato da biblioteca vale hoje para três escolas.",
                                    omission_allowed=True)["issues"] if i.get("rewording") == "now_said_otherwise"]
        self.assertEqual([i["severity"] for i in found], ["major"])


class TheNouns(unittest.TestCase):
    def test_caso_and_prova_as_nouns(self):
        self.assertEqual(critical("O caso ocorreu na madrugada de domingo, perto da ponte, e a polícia investiga o caso.", "O episódio ocorreu na madrugada de domingo, perto da ponte.", True), [])
        self.assertEqual(critical("A prova do concurso dura quatro horas.", "O exame do concurso dura quatro horas.", False), [])

    def test_the_condition_stays(self):
        for source, text in (("Caso chova, a feira muda para o ginásio.", "A feira muda para o ginásio."),
                             ("No caso de chuva, a feira muda para o ginásio.", "Com chuva ou sol, a feira muda para o ginásio.")):
            self.assertIn("condition_changed", [i["code"] for i in compare(source, text)["issues"]], source)


NEWS = """Brasil • 1 de setembro de 2025

A ponte do rio Claro foi reaberta na tarde de sexta-feira (29), depois de reforma. No dia 10 passado, a prefeitura tinha adiado a obra."""


class TheDateAtTheTop(unittest.TestCase):
    def test_the_month_comes_from_the_top(self):
        self.assertEqual(critical(NEWS, "Em 29 de agosto de 2025, a ponte do rio Claro foi reaberta, depois de reforma."), [])
        self.assertEqual(critical(NEWS.replace("1 de setembro", "16 de setembro"), "Em 10 de setembro, a prefeitura tinha adiado a obra da ponte do rio Claro."), [])

    def test_another_day_or_month_is_no_date_of_the_source(self):
        for day in ("28 de agosto de 2025", "29 de julho de 2025", "29 de agosto de 2024"):
            self.assertTrue(critical(NEWS, f"Em {day}, a ponte do rio Claro foi reaberta, depois de reforma."), day)


class CountedInTens(unittest.TestCase):
    def test_the_same_amount(self):
        for source, text in (("O parque abriga mais de uma centena de espécies raras de aves do cerrado.", "O parque abriga mais de cem espécies raras de aves."),
                             ("A diretora tem mais de duas décadas de experiência em escolas rurais.", "A diretora tem mais de vinte anos de experiência em escolas."),
                             ("A cada bimestre, os sócios escolhem as fotografias expostas no beco.", "A cada dois meses, os sócios escolhem as fotografias do beco.")):
            self.assertEqual(critical(source, text), [], text)

    def test_another_amount(self):
        self.assertTrue(critical("A diretora tem mais de duas décadas de experiência em escolas rurais.", "A diretora tem mais de trinta anos de experiência em escolas."))
        self.assertTrue(critical("A diretora tem décadas de experiência em escolas rurais.", "A diretora tem dez anos de experiência em escolas."))


class NamesInAnotherForm(unittest.TestCase):
    def severity(self, source: str, text: str, name: str) -> str:
        return next((i["severity"] for i in compare(source, text, omission_allowed=True)["issues"] if i["code"] == "span_added" and i.get("text") == name), "")

    def test_a_question_and_no_failure(self):
        for source, text, name in (("A LDO deste ano prevê menos obras que a anterior, disse o consultor da comissão.", "O consultor comparou as LDOs e disse que há menos obras.", "LDOs"),
                                   ("A deputada @lidiaprado também foi atacada quando chegou à delegacia do centro.", "A deputada Lídia Prado também foi atacada na delegacia.", "Prado"),
                                   ("A rádio Deutche Welle tem três milhões de ouvintes em espanhol, segundo o relatório.", "Segundo o relatório, a Deutsche Welle tem três milhões de ouvintes.", "Deutsche")):
            self.assertEqual(self.severity(source, text, name), "major", name)

    def test_another_name_still_fails(self):
        source = "O diretor Marcelo Antunes abriu a mostra de cinema da cidade na terça-feira, com duzentos convidados."
        self.assertEqual(self.severity(source, "O diretor Marcelo Teixeira abriu a mostra de cinema da cidade.", "Teixeira"), "critical")


class WhatOnlyTheReaderDecides(unittest.TestCase):
    SOURCE = ("O protagonista, longe de ser um herói tradicional, vive uma tragédia no deserto. A crítica elogiou a fotografia. "
              "O diretor filmou em três cidades, e a equipe dormiu em barracas.")

    def test_a_denial_said_without_nao(self):
        report = compare(self.SOURCE, "O protagonista não é um herói tradicional e vive uma tragédia no deserto.", omission_allowed=True)
        self.assertNotEqual(report["status"], "fail")
        said = page(report, True)
        self.assertIn("Decida primeiro", said)
        self.assertIn("longe de ser um herói", said)

    def test_the_same_sentence_but_for_the_nao_still_fails(self):
        self.assertEqual(compare(self.SOURCE, "A crítica não elogiou a fotografia. O diretor filmou em três cidades.", omission_allowed=True)["status"], "fail")

    def test_a_cause_put_on_is_never_silent(self):
        report = compare(self.SOURCE, "O diretor filmou em três cidades. Por isso, a equipe dormiu em barracas.", omission_allowed=True)
        self.assertNotEqual(report["status"], "no_deterministic_issues")
        self.assertIn("por isso", page(report, True))


class TheWeekdayOfTheDateAtTheTop(unittest.TestCase):
    DEPOSITION = "Brasil • 19 de agosto de 2005\n\nO tesoureiro do clube prestou depoimento ontem (18) em Lagoa Verde para a comissão, e a votação foi adiada."

    def status(self, source, text):
        return compare(source, text, omission_allowed=True)["status"]

    def test_the_weekday_the_calendar_gives(self):
        self.assertEqual(self.status(self.DEPOSITION, "O tesoureiro do clube depôs na quinta-feira (18) em Lagoa Verde."), "review_required")

    def test_another_weekday_fails(self):
        self.assertEqual(self.status(self.DEPOSITION, "O tesoureiro do clube depôs na quarta-feira (18) em Lagoa Verde."), "fail")

    def test_the_date_in_full_says_today(self):
        source = "6 de dezembro de 2024\n\nOs dois clubes assinaram hoje o acordo da piscina, negociado havia vinte anos, e a obra começa em março."
        self.assertNotEqual(self.status(source, "Os dois clubes assinaram em 6 de dezembro de 2024 o acordo da piscina."), "fail")
        self.assertEqual(self.status(source, "Os dois clubes assinaram em 7 de dezembro de 2024 o acordo da piscina."), "fail")

    def test_the_date_at_the_top_is_left_out_like_a_title(self):
        source = "14 de junho de 2025\n\nO conselho aprovou na terça-feira, 10 de junho, a reforma da ponte, que custa 30 mil reais, segundo a ata."
        report = compare(source, "O conselho aprovou na terça-feira, 10 de junho, a reforma da ponte.", omission_allowed=True)
        self.assertEqual([i["severity"] for i in report["issues"] if i.get("text") == "14 de junho de 2025"], ["major"])


class TodayAsNowadays(unittest.TestCase):
    SOURCE = "A convenção foi assinada em 2001 e está ratificada por 67 países. Ela cuida de crimes na rede. A reunião do conselho será na sexta."

    def test_the_present_state_is_a_question(self):
        report = compare(self.SOURCE, "A convenção cuida de crimes na rede e hoje está ratificada por 67 países.", omission_allowed=True)
        self.assertEqual([(i["severity"], i["rewording"]) for i in report["issues"] if i.get("text") == "hoje"], [("major", "now_said_otherwise")])

    def test_a_day_that_is_not_the_one_fails(self):
        for text in ("A reunião do conselho é hoje.", "A reunião do conselho será hoje."):
            with self.subTest(text):
                self.assertEqual(compare(self.SOURCE, text, omission_allowed=True)["status"], "fail")


class TheProofAndTheExam(unittest.TestCase):
    def test_a_cause_that_became_a_concession_still_fails(self):
        source = "A biblioteca fechou na terça-feira por causa de um vazamento no telhado. O acervo foi levado para a escola vizinha, que tem uma sala vazia."
        self.assertEqual(compare(source, "A biblioteca fechou na terça-feira apesar de um vazamento no telhado.", omission_allowed=True)["status"], "fail")


if __name__ == "__main__":
    unittest.main()
