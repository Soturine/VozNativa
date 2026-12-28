"""v0.79: false warnings that were left on whole published texts (docs/releases/v0.79/PLAN.md)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.diagnose import diagnose


def _types(text):
    return [d["type"] for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]


class Published(unittest.TestCase):
    def test_a_passage_announced_as_a_quotation_is_not_a_repetition(self):
        said = "A oficina abriu as portas para os vizinhos do bairro e ensinou a consertar bicicletas."
        self.assertNotIn("repeated_sentence", _types(f"{said}\n\nChoveu muito.\n\nO cartaz da entrada dizia:\n\n{said}"))
        self.assertIn("repeated_sentence", _types(f"{said} Choveu muito. {said}"))

    def test_then_with_a_comma_draws_a_conclusion(self):
        self.assertNotIn("tense_switch", _types("O padeiro investiu na loja nova e perdeu dinheiro. Então, ele perde numa ponta e ganha na outra."))
        self.assertIn("tense_switch", _types("Em 1920 ele fundou o jornal e contratou dois redatores. Em 1922 vende a empresa e viaja para Lisboa. Depois voltou e abriu uma livraria."))

    def test_the_title_of_a_book_keeps_its_hyphen(self):
        self.assertNotIn("old_hyphen", _types("Ele escreveu Atividades Agro-marítimas em Portugal, livro de 1975."))
        self.assertIn("old_hyphen", _types("As atividades agro-marítimas em Portugal cresceram."))

    def test_a_spanish_sentence_gets_no_pronoun_rule(self):
        self.assertNotIn("pronoun_place", _types("Me di cuenta de que a muchas personas les pasa lo mismo porque el folklore está pensado así."))
        self.assertIn("pronoun_place", _types("Me parece que vai chover hoje à tarde."))

    def test_what_the_first_reading_showed(self):
        silent = (("plural_agreement", "Os presos cuidavam dos medida. Todos sabiam quem eram os medida. A cela dos medida ficava no fundo."),
                  ("plural_agreement", "A empresa manteve o chamado business as usual depois da crise."),
                  ("repeated_word", "O solo tinha 0,34 kg kg -1 de água na coleta."), ("repeated_word", "Queremos escola boa e tanto tanto mais para o bairro."),
                  ("missing_accent", "Ela teve uma origem que a distancia da mãe."), ("missing_accent", "O texto instancia o tipo de risco que ele corre."),
                  ("missing_accent", "Ele vive em outra e\u0301poca e lê muito sobre ela."), ("missing_accent", "Voces Bolivianas é um projeto de mídia cidadã."),
                  ("lost_crase", "Quanto os presidentes pressionam?"), ("old_hyphen", "No Sina Micro-blog, a notícia correu."), ("old_hyphen", "O nome vem de movido por si (auto-móvel) e ficou."),
                  ("written_apart", "Escolheram os finalistas em longa e curta metragens."), ("ter_existential", "A enfermeira contou: Tem mulheres que ficam inibidas [...] e saem."))
        for kind, text in silent:
            self.assertNotIn(kind, _types(text), text)
        for kind, text in (("plural_agreement", "Os vizinhos cuidavam dos cachorro da casa."), ("repeated_word", "O filho comprou um um caderno."), ("missing_accent", "A distancia entre as casas aumentou muito."),
                           ("lost_crase", "Quanto os presidentes da região, falta contar o começo."), ("misspelling", "As mídias socias mudaram a campanha."), ("ter_existential", "Tem muita gente na fila.")):
            self.assertIn(kind, _types(text), text)


if __name__ == "__main__":
    unittest.main()
