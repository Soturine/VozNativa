"""v0.36: "para mim" before an infinitive is named when it stands for "para eu", not when it is an opinion, comes after a
judgement ("é difícil para mim aceitar") or is not followed by a verb at all."""
import unittest

from voznativa.diagnose import diagnose

FORMAL = {"register": {"value": "academic", "source": "explicit"}}
NOT_A_VERB = ("Envie o arquivo para mim por e-mail.", "O gerente disse que para mim qualquer horário serve.", "Guarde isso para mim por favor.",
              "O recado chegou para mim por engano.", "A vizinha trouxe para mim flor e bolo.")
OPINION = ("Para mim apagar o aviso é um absurdo.", "O prazo venceu, mas para mim cancelar a festa seria pior.", "Acho que para mim viajar cedo é cansativo.",
           "Concordo com o Davi: para mim trocar a ordem ajuda.", "O chefe saiu. Pra mim ter dois turnos é demais.")
JUDGED = ("É difícil para mim aceitar essa proposta.", "Foi uma honra para mim conhecer a poetisa.", "Era um sonho para mim cantar ali.",
          "Seria muito importante para mim terminar o curso.", "Foi mais fácil para mim explicar do que para eles.", "Não faz sentido para mim vender agora.",
          "Ficou impossível para mim abrir a loja aos domingos.", "Foi libertador para mim escrever aquela carta.", "Que surpresa não foi para mim encontrar a casa vazia!",
          # second attempt
          "É muito engraçado para mim ver a turma reunida.", "Era arriscado para mim viajar sozinho.", "Foi mais sofrido para mim perder em casa.",
          "Tornou-se rotina para mim acordar às cinco.", "Significa muito para mim cantar com ela.", "Está fora de questão para mim vender o sítio.",
          "Não tem problema nenhum para mim trocar de turno.", "Tanto faz para mim sair hoje ou amanhã.")
SLIP = ("O gerente mandou o contrato para mim assinar.", "Trouxeram a lista pra mim conferir.", "Isso é para mim fazer amanhã?",
        "Pediram para mim esperar na sala.", "O livro é grande demais para mim ler em um dia.", "Sobrou uma parede para mim pintar.",
        "Falta uma semana para mim entregar o projeto.", "Deixaram a chave para mim poder entrar.", "A mesa veio desmontada para mim montar.",
        "A porta foi destrancada para mim entrar.", "O portão ficou fechado para mim consertar.")


def _named(text, context=None):
    return [d["text"] for d in diagnose(text, context)["diagnostics"] if d["type"] == "para_mim_infinitive"]


class ParaMim(unittest.TestCase):
    def test_what_is_right_is_not_named(self):
        for name, texts in (("not a verb", NOT_A_VERB), ("opinion", OPINION), ("judgement", JUDGED)):
            for text in texts:
                for context in (None, FORMAL):
                    with self.subTest(text, kind=name):
                        self.assertEqual(_named(text, context), [])

    def test_the_slip_is_still_named_and_only_suggested(self):
        for text in SLIP:
            for context in (None, FORMAL):
                with self.subTest(text):
                    self.assertEqual(len(_named(text, context)), 1)
                    self.assertEqual({d["action"] for d in diagnose(text, context)["diagnostics"] if d["type"] == "para_mim_infinitive"}, {"suggest"})

    def test_two_in_one_sentence_are_read_apart(self):
        self.assertEqual(_named("Foi difícil para mim sair, e deixaram a conta para mim pagar."), ["para mim pagar"])

    def test_a_long_sentence_is_read_in_time(self):
        import time
        text = "O aviso " + "é claro e " * 4000 + "chegou " + "para mim ver " * 400 + "."
        start = time.perf_counter()
        diagnose(text)
        self.assertLess(time.perf_counter() - start, 20)


if __name__ == "__main__":
    unittest.main()
