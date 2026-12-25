"""v0.37: "narration switches to the present" is named when a sentence tells an event of the past scene in the present, not when
it describes ("faz limite com"), nor when the present-tense verb was never a verb ("durante", "não")."""
import unittest

from voznativa.diagnose import diagnose

NO_PRESENT = ("O navio partiu cedo. Em 1858, os colonos cederam formalmente as terras.", "Ela comprou o sítio. Durante a reforma, dormiu na varanda.",
              "O prefeito assinou a lei. O comércio não abriu naquele dia.", "O grupo gravou o disco. Em 1902 obteve um prêmio em Santos.")
DESCRIBES = ("O município foi criado em 1990. Faz limite com três cidades.", "A gruta foi descoberta em 1920. Fica em terreno privado.",
             "O filme foi lançado em 2011. O filme faz parte de uma trilogia iniciada em 2008.", "A banda gravou o disco. Atualmente, ela toca em festas.",
             "A ponte foi erguida em 1950. A ponte, reformada em 1988, é classificada como histórica.", "O clube venceu a copa. Desde 2002, disputa a segunda divisão.",
             "O sino foi fundido em 1870. O campo, descoberto em 1988, é classificado como raro.", "Ele nasceu no porto. É o filho mais velho da casa.",
             "O bairro cresceu muito. Quando chove, a água entra nas casas.", "O aparelho chegou ontem. Ele vem de fábrica com dois cabos.",
             "O curso começou pequeno. O programa, fundado em 1988, realiza trocas entre duas escolas.",
             "Ele escreveu três ensaios. Em Notas do Campo (1922) ele faz uma crítica à teoria.",
             "O barco foi entregue ontem. Ele chega aos 23 nós em velocidade máxima.",
             "O santo viveu na serra. A festa é em julho, mas em 27 de julho é celebrado também na vila.",
             "O museu abriu as portas. O museu integra a rede de casas históricas.",
             "Marta sai de casa e o carro quebrou. No dia seguinte, Marta encontra a chave.")
SWITCH = ("Ana abriu a porta. Ana entra na sala e acende a luz.", "Davi vendeu o hotel. Em 1946 Davi se casa com uma pianista.",
          "O rei morreu na praia. No ano seguinte, o filho assume o trono.", "O senado chamou o general do exílio. Ele escolhe um velho amigo como ajudante.",
          "A lei criou a vila. Em 1876, a vila é elevada a cidade.", "O jornal fechou as portas. Pouco depois, surge uma revista no mesmo prédio.",
          "O tenente voltou da guerra. Dois meses depois, é transferido para o norte.", "Ela passou a juventude no interior. Os músicos visitam a cantora em 1993.",
          "Ela estreou no palco em 2004. Em 2006, a atriz interpreta uma rainha.", "O grupo lançou um disco. Em 22 de maio, lança mais um.",
          "O teatro fechou por um ano. Em novembro, o prefeito organiza uma festa.", "O porto cresceu. Com a obra, a vila passa a receber navios maiores.")


def _named(text, context=None):
    return [d for d in diagnose(text, context)["diagnostics"] if d["type"] == "tense_switch"]


class TenseSwitch(unittest.TestCase):
    def test_no_warning_without_a_present_tense_verb(self):
        for text in NO_PRESENT:
            with self.subTest(text):
                self.assertEqual(_named(text), [])

    def test_no_warning_for_what_only_describes(self):
        for text in DESCRIBES:
            with self.subTest(text):
                self.assertEqual(_named(text), [])

    def test_the_switch_is_still_named_and_only_suggested(self):
        for text in SWITCH:
            with self.subTest(text):
                self.assertEqual([(d["class"], d["action"]) for d in _named(text)], [("unresolved_ambiguity", "suggest")])

    def test_fiction_keeps_its_present(self):
        self.assertEqual(_named(SWITCH[0], {"genre": {"value": "literary", "source": "explicit"}}), [])

    def test_a_long_sentence_is_read_in_time(self):
        import time
        text = "O barco partiu. Em 1946 " + "o vento norte entrada " * 6000 + "."
        start = time.perf_counter()
        diagnose(text)
        self.assertLess(time.perf_counter() - start, 20)


if __name__ == "__main__":
    unittest.main()
