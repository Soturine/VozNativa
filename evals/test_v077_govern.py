"""v0.77: what a word asks of the next one: "não sei porque ele saiu", "a cidade que eu moro", "pode vim", "os mesmo critérios", "cuja foi premiada"."""
import unittest

from voznativa import govern
from voznativa.compare import compare
from voznativa.diagnose import diagnose


def _fixes(text: str) -> list[tuple[str, str, str | None]]:
    return [(k, text[a:b], fix) for k, a, b, _, fix in govern.find(text)]


class Govern(unittest.TestCase):
    def test_the_reason_somebody_asks_for(self):
        for text, fix in (("Não sei porque a loja fechou.", "por que"), ("A loja fechou e ninguém sabe porque.", "por quê"), ("Gostaria de saber porque a feira mudou de rua.", "por que"),
                          ("Quero entender o porque.", "porquê"), ("Não sei porque mas gostei da peça.", "por quê"), ("Ela perguntou porque nunca voltei.", "por que"), ("É difícil de entender porque a loja fechou.", "por que"), ("Isso explica porque, segundo ela, a loja fechou.", "por que"), ("Agora entendo porque ela viajou.", "por que")):
            self.assertEqual(_fixes(text), [("why_form", "porque", fix)], text)
        for text in ("Eu sei porque vi a porta aberta.", "Ninguém sabe porque nunca contamos.", "Os planos são fáceis de entender porque são curtos.", "Não posso explicar porque é segredo.", "Não sei, porque ninguém me contou.", "Leu «Se Não Sabe Porque É Que Pergunta».", "Fez nova pergunta porque não ouviu."):
            self.assertEqual(_fixes(text), [], text)

    def test_que_without_its_preposition(self):
        for text, fix in (("A cidade que eu moro é pequena.", "em que"), ("A empresa que trabalhei mudou de nome.", "em que"), ("Os dados que dispomos são antigos.", "de que"),
                          ("Os torneios que o clube participou foram dois.", "de que"), ("O livro que me refiro é outro.", "a que"), ("São poucas as pessoas que eu confio.", "em que")):
            self.assertEqual(_fixes(text), [("relative_preposition", "que", fix)], text)
        for text in ("As famílias que precisam, avisem.", "Tenho a impressão que ele precisa.", "Foi nesta casa que ela nasceu.", "É dessa atitude que precisamos.", "É à tradução que me refiro.",
                     "Existe um registro que a ela se refere.", "O teste demonstra que os alunos precisam.", "Os dados que ele precisa enviar chegaram.", "A realidade que eu vivi foi outra.",
                     "São os muros que o circundam pertencem à escola.", "Os fatos que a lei dispõe são outros.", "Ela afirmou aos jornais que ela nasceu na vila.", "São bens que precisamos nos esforçar para manter.", "Um fato que a maioria acredita não ter ocorrido.", "A cidade em que eu moro é pequena."):
            self.assertEqual(_fixes(text), [], text)

    def test_vir_after_another_verb(self):
        for text in ("Ela pode vim amanhã.", "Antes de vim, avise.", "O convite tem que vim da diretora."):
            self.assertEqual([f[2] for f in _fixes(text)], ["vir"], text)
        for text in ("Ontem eu vim cedo.", "Sei de onde vim.", "Eu vim para ajudar."):
            self.assertEqual(_fixes(text), [], text)

    def test_the_same_ones(self):
        self.assertEqual(_fixes("Os mesmo critérios valem para as outra turmas."), [("same_plural", "mesmo", "mesmos"), ("same_plural", "outra", "outras")])
        for text in ("Os mesmos critérios valem.", "O mesmo ônibus passa às seis.", "Fez o próprio lápis.", "Só havia canoas, e essas mesmo pequenas."):
            self.assertEqual(_fixes(text), [], text)

    def test_whose(self):
        self.assertEqual(_fixes("A atriz, cuja foi premiada, saiu."), [("whose_alone", "cuja", "que")])
        self.assertEqual(_fixes("O grupo, cujo também gravou um disco, acabou."), [("whose_alone", "cujo", None)])
        self.assertEqual(_fixes("As mesmo foram usadas depois."), [("same_plural", "mesmo", "mesmas")])
        for text in ("A atriz, cuja filha foi premiada, saiu.", "O dito cujo não apareceu.", "O Hotel Cujas foi reformado.", "Fez uma exigência cuja não aceitação leva à greve.", "Leu o autor cujo já famoso livro esgotou."):
            self.assertEqual(_fixes(text), [], text)

    def test_what_is_sent_and_time_gone_by(self):
        self.assertEqual(_fixes("Segue anexo as planilhas do mês."), [("sent_plural", "Segue anexo", "Seguem anexas")])
        self.assertEqual(_fixes("Segue em anexo a planilha do mês."), [])
        self.assertEqual(_fixes("A votação terminou a muito tempo."), [("ha_time", "a", "há")])
        self.assertEqual(_fixes("Daqui a pouco tempo a votação terminou."), [])

    def test_only_suggested_and_accepted_by_compare(self):
        for text in ("Não sei porque a loja fechou.", "A cidade que eu moro é pequena.", "Os dados que dispomos são antigos.", "Ela pode vim amanhã.", "Os mesmo critérios valem para todos.",
                     "A votação terminou a muito tempo.", "Segue anexo os documentos do mês."):
            found = [d for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"] if d.get("fix")]
            self.assertTrue(found, text)
            d = found[0]
            self.assertEqual(d["action"], "suggest", text)
            self.assertNotEqual(compare(text, text[:d["start"]] + d["fix"] + text[d["end"]:])["status"], "fail", text)

    def test_two_rules_that_know_the_same_slip_say_it_once(self):
        found = [(d["type"], d["text"], d.get("fix")) for d in diagnose("A votação terminou a muito tempo.", {"register": {"value": "professional-formal"}})["diagnostics"]]
        self.assertEqual(found, [("ha_time", "a", "há")])
        found = [(d["type"], d.get("fix")) for d in diagnose("Os último capítulos são bons.", {"register": {"value": "professional-formal"}})["diagnostics"]]
        self.assertEqual(found, [("same_plural", "últimos")])

    def test_compare_reads_a_told_question(self):
        text = "Quero saber porque a feira fechou, e ela fechou porque choveu."
        self.assertEqual(compare(text, text.replace("porque a", "por que a"))["issues"], [])
        self.assertEqual(compare("A feira fechou porque choveu.", "A feira fechou. Choveu.")["status"], "fail")
        self.assertNotEqual(compare("A feira fechou porque a rua alagou.", "A rua alagou porque a feira fechou.")["status"], "no_deterministic_issues")


if __name__ == "__main__":
    unittest.main()
