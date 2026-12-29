"""v0.92: the agreement that gets lost after the noun (docs/releases/v0.92/PLAN.md)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.diagnose import diagnose


def _fixes(text):
    return [(d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"] if d["action"] != "preserve"]


class Agreement(unittest.TestCase):
    def test_the_plural_that_stops_at_the_noun(self):
        for text, said in {"As casas bonita ficam na rua de cima.": ("bonita", "bonitas"), "Comprei uns livros velho na feira.": ("velho", "velhos"),
                           "As crianças ficaram feliz com o presente.": ("feliz", "felizes"), "Os pratos estavam sujo demais.": ("sujo", "sujos"),
                           "Perdi as duas chave da garagem.": ("chave", "chaves"), "As mudanças climática preocupam os pescadores.": ("climática", "climáticas"),
                           "Os exercícios foram difícil para a turma.": ("difícil", "difíceis"), "As receitas foram entregue ontem.": ("entregue", "entregues")}.items():
            self.assertIn(said, _fixes(text), text)

    def test_nouns_in_r_and_z(self):
        for text, said in {"Os professor chegaram cedo.": ("professor", "professores"), "As mulher da feira reclamaram.": ("mulher", "mulheres"),
                           "Todos os lugar estavam cheios.": ("lugar", "lugares"), "Os maior barcos ficam no porto.": ("maior", "maiores")}.items():
            self.assertIn(said, _fixes(text), text)

    def test_the_gender_of_who_it_is_about(self):
        for text, said in {"A reunião foi adiado para sexta.": ("adiado", "adiada"), "O problema foi resolvida ontem.": ("resolvida", "resolvido"),
                           "Ela ficou cansado depois da aula.": ("cansado", "cansada"), "Eles foram declaradas vencedores.": ("declaradas", "declarados")}.items():
            self.assertIn(said, _fixes(text), text)

    def test_the_verb_without_its_accent(self):
        for text in ("Isso e importante para nós.", "A resposta e simples, basta ligar.", "Tudo e possível quando se tenta."):
            self.assertIn(("e", "é"), _fixes(text), text)

    def test_what_agrees_with_something_else_is_left_alone(self):
        for text in ("Isso torna a vida das pessoas mais fácil.", "A foto das manifestações publicada no jornal é antiga.", "As línguas portuguesa e francesa são lindas.", "Os setores público e privado assinaram o acordo.",
                     "A princípio foi decidido que não haveria feira.", "A seguir foi mostrado o vídeo.", "A pedido do pai foi marcado outro dia.", "Os dois lado a lado caminharam até a praia.",
                     "Quando chamo a função que a utiliza é mostrado um erro.", "A gente foi convidado para a festa.", "Isso serve para nos auxiliar na escola.", "Eles se entenderiam uns aos outros melhor.",
                     "Essas perdas foram motivo de piada.", "As pessoas estão demasiado cansadas.", "Isso e muito mais você encontra na feira.", "Voltaram às suas cidades natal.", "Muitas vezes esquecida, a praça reabriu.",
                     # the wrong ones of the conference
                     "O objeto que a contém é apagado no fim.", "As frases que parecem enunciado de prova cansam.", "Mudei as duas media queries do site."):
            self.assertEqual(_fixes(text), [], text)


if __name__ == "__main__":
    unittest.main()
