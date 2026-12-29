"""v0.95: slips of the fingers, what they are told apart from, and what changes in a long text."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from voznativa.diagnose import diagnose
from voznativa.typos import meant  # noqa: E402


def found(text: str) -> list[tuple[str, str | None]]:
    return [(d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"] if d["type"] == "typo"]


PLAIN = "O levantamento reuniu documentos do arquivo municipal e comparou as plantas das duas margens do canal. As medidas foram repetidas em três estações do ano, com o mesmo aparelho e na mesma altura da régua. "


def article(passage: str) -> str:
    return PLAIN * 9 + "\n\n" + passage + "\n\n" + PLAIN * 9


class SlipsOfTheFingers(unittest.TestCase):
    def test_one_letter_out_of_place(self):
        for text, pairs in {"O tranporte atrasou e o arqiuvo sumiu.": [("tranporte", "transporte"), ("arqiuvo", "arquivo")],
                            "O barco parou, diretamete no meio do canal.": [("diretamete", "diretamente")], "A equipe teve a possiblidade de voltar.": [("possiblidade", "possibilidade")],
                            "A váriavel muda automáticamente, e o algorítmo quebra.": [("váriavel", "variável"), ("automáticamente", "automaticamente"), ("algorítmo", "algoritmo")]}.items():
            with self.subTest(text):
                self.assertEqual(found(text), pairs)

    def test_a_space_that_is_missing(self):
        self.assertEqual(found("Deu certo, mas ocontrário também acontece, e aimagem some."), [("ocontrário", "o contrário"), ("aimagem", "a imagem")])
        self.assertEqual(found("As peças relacionadasà ponte chegaram."), [("relacionadasà", None)])

    def test_words_that_exist_and_words_the_language_builds(self):
        for text in ("A cromite e o carbeno estão na lista dos mestrandos.", "O programa imprime o que foi printado no console.", "Vamos reaplicar a regra e recarregar a página.", "Ela se solidariza com os vizinhos e fala cinicamente do resto.",
                     "O tema é atemporal, e a plateia, apolitizada.", "A muriçoca picou a gurizada na várzea.", "O autor cita a poiética e a enunciante.", "A relação é dicotômica, e o objeto tem mutabilidade.",
                     "La compañía necesita caminar con esperanza y buscar el camino.", "Eu contribuí, e ela vencerá.", "Chegámos cedo e falámos com todos.", "Em Portugal, o texto foi direccionado ao público económico."):
            with self.subTest(text):
                self.assertEqual(found(text), [])

    def test_a_rare_term_and_a_slip_that_look_the_same(self):
        """Neither shows a sign of its own, and the rule says nothing of either: better to miss "enfretamento" than to accuse "chancelamento"."""
        for text in ("O chancelamento do contrato saiu ontem.", "O exame otológico mostrou a patência do canal.", "Fizeram uma lombotomia no paciente.", "As pactuações entre os municípios foram revistas.",
                     "O grupo oposicional votou contra.", "O enfretamento da cheia depende de barcos.", "Ela usa uma máscara antigás e aparelho préuso."):
            with self.subTest(text):
                self.assertEqual(found(text), [])

    def test_the_signs_of_a_slip(self):
        for text, pair in {"O tnecido da vela rasgou.": ("tnecido", "tecido"), "O autor nega desssas ideias a metade.": ("desssas", "dessas"), "Houve melhora da audiçáo depois do exame.": ("audiçáo", "audição"),
                           "O preço poderâ mudar, e o barco tornarâ a sair.": ("poderâ", "poderá")}.items():
            with self.subTest(text):
                self.assertIn(pair, found(text))
        self.assertIn(("tornarâ", "tornará"), found("O preço poderâ mudar, e o barco tornarâ a sair."))
        self.assertEqual(found("O livro se chama Filosofía y poesía de las teorías."), [])

    def test_what_the_second_conference_showed(self):
        self.assertEqual([meant(w) for w in ("recberá", "minahs", "praeceptor")], ["receberá", None, None])

    def test_no_form_is_guessed(self):
        for text in ("Olhe o ciculo no quadro.", "Falta implentar a rotina."):                  # "ciclo" or "círculo"; "implementar" is two letters away, and "implantar" one
            with self.subTest(text):
                self.assertEqual(found(text), [])

    def test_names_paths_and_pieces(self):
        for text in ("Abra src/arqiuvo.txt e chame o Tranporte.", "O grupo r ealiza a festa, e o protocolo fonoaud iológico mudou.", "O campo tem " + "ab" * 2500 + " dentro."):
            with self.subTest(text[:40]):
                self.assertEqual(found(text), [])


class LongTexts(unittest.TestCase):
    def test_a_sign_is_enough(self):
        self.assertEqual(found(article("A possiblidade da cheia preocupa a vila.")), [("possiblidade", "possibilidade")])

    def test_a_term_that_comes_back_or_stands_alone(self):
        for passage in ("A adminstração remou cedo. A adminstração venceu a prova.", "A canoagista remou cedo. A canoagista venceu a prova.", "O remador tinha braço falciforne na radiografia."):
            with self.subTest(passage):
                self.assertEqual(found(article(passage)), [])

    def test_two_letters_swapped_are_enough(self):
        self.assertEqual(found(article("As desginações dos barcos mudaram.")), [("desginações", "designações")])


class NothingAlone(unittest.TestCase):
    def test_every_one_is_a_suggestion(self):
        self.assertTrue(all(d["action"] == "suggest" for d in diagnose("O tranporte atrasou.", {"register": {"value": "professional-formal"}})["diagnostics"]))


if __name__ == "__main__":
    unittest.main()
