"""v0.96: what a blind reading showed that still went by, and right sentences of articles that looked like a slip."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from voznativa.diagnose import diagnose  # noqa: E402

FORMAL = {"register": {"value": "professional-formal"}}


def found(text: str, *kinds: str) -> list:
    return [(d["text"], d.get("fix")) for d in diagnose(text, FORMAL)["diagnostics"] if not kinds or d["type"] in kinds]


class StillWentBy(unittest.TestCase):
    def test_each_is_said(self):
        for text, pair in {
            "Será listado os pedidos do dia.": ("Será listado", "Serão listados"), "Está sendo usado duas mesas na sala.": ("Está sendo usado", "Estão sendo usadas"),
            "Nenhuma das soluções deram certo.": ("deram", "deu"), "Cada um dos alunos trouxeram um livro.": ("trouxeram", "trouxe"), "Nenhum dos vizinhos chegaram cedo.": ("chegaram", "chegou"),
            "Caso ele quiser vir, me avise.": ("quiser", "queira"), "Caso eu já tiver a chave, aviso.": ("tiver", "tenha"), "Caso for viajar, leve água.": ("for", "vá"),
            "De onde vem essas informações?": ("vem", "vêm"), "A operação foi bem sucedida.": ("bem sucedida", "bem-sucedida"), "O forno sempre esta dando defeito.": ("esta", "está"),
            "O jornal trás novidades.": ("trás", "traz"), "Chegou os livros novos.": ("Chegou", "Chegaram"),
            "Vou te ajuda amanhã.": ("ajuda", "ajudar"), "Gostaria de sabe a resposta.": ("sabe", "saber"), "Ele quer compra um carro.": ("compra", "comprar"),
        }.items():
            with self.subTest(text):
                self.assertIn(pair, found(text))

    def test_what_is_right_stays(self):
        for text in ("Será feito várias vezes.", "Os papéis em cada uma das gavetas estão velhos.", "Neste caso, for quem for, abra.", "Se o caso for grave, ligue.", "Em último caso tiver paciência.",
                     "Um deles saiu.", "Todas e cada uma dessas cartas foram lidas.", "O topos aparece no sermão.", "Falta um antivírus.", "É um simples aviso.", "O francês chegou.", "Quarenta e um pratos caíram.", "Comprei um lápis e um ônibus de brinquedo.",
                     "O que você quer resolve o problema.", "Se não quer começa outro assunto.", "Ela vai para casa.", "Ele não pode nada.", "Ele quer ajuda.", "Preciso de ajuda com a mudança.",
                     "Olhou para trás os dois lados.", "Dias trás dias.", "Até que esta sendo a primeira."):
            with self.subTest(text):
                self.assertEqual(found(text, "participle_number", "verb_agreement", "future_subjunctive", "number_clash", "lost_r", "tras_traz"), [])

    def test_nothing_is_changed_alone(self):
        for text in ("Será listado os pedidos do dia.", "Caso ele quiser vir, me avise.", "Vou te ajuda amanhã.", "O jornal trás novidades."):
            with self.subTest(text):
                self.assertEqual({d["action"] for d in diagnose(text, FORMAL)["diagnostics"]}, {"suggest"})


class RightSentencesOfArticles(unittest.TestCase):
    """Each with a slip beside it that must go on being said."""

    def test_they_are_left_alone(self):
        for text in ("O nível cai até que esta coincida com a margem.", "A gestão é importante, porque esta influencia a outra.", "Uma letra maior que o normal foi utilizada no livro.",
                     "A venda e o consumo no local são característica de um bairro.", "Há um padrão de crescimento de pelos masculino.", "Torna-se quem se é é a tarefa do livro.",
                     "A pressão alta não associada a doença cardíaca é comum.", "A participação estava associada a menor confiança.", "As questões exigiam do candidato a identificação do autor.",
                     "Foi adaptada a metodologia do instituto.", "O risco foi escrito em baixo, moderado e alto.", "No mundo cristão pós idade média, a figura muda.", "A noção de das Ding é difícil."):
            with self.subTest(text):
                self.assertEqual(found(text), [])

    def test_the_slips_beside_them(self):
        for text, kind in {"Ela disse que esta cansada.": "esta_estar", "Falta a influencia do pai.": "accent_in_context", "As caixas foram levado para o porto.": "participle_number",
                           "Ele foi atendido pelos funcionário do posto.": "plural_agreement", "O valor que me é passado é é errado.": "repeated_word", "O atraso foi devido a doença do autor.": "singular_crase",
                           "O livro ficou em baixo da mesa.": "connective", "A reunião pós almoço atrasou.": "written_apart"}.items():
            with self.subTest(text):
                self.assertIn(kind, [d["type"] for d in diagnose(text, FORMAL)["diagnostics"]])


if __name__ == "__main__":
    unittest.main()
