"""v0.83: what made a right summary fail: a label in bold read as a new name, "hoje" for "atualmente", "o caso" read as a condition."""
import unittest

from voznativa.compare import compare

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


if __name__ == "__main__":
    unittest.main()
