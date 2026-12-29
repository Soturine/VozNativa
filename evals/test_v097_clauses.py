"""v0.97: slips of the clause that three blind readings showed going by, and the right sentences beside them."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from voznativa.diagnose import diagnose  # noqa: E402

FORMAL = {"register": {"value": "professional-formal"}}
SLIPS = {
    "Gosto do bairro mas, não moro lá.": ("comma_after_joint", "mas"),
    "Mas, o portão não abriu.": ("comma_after_joint", "Mas"),
    "Fiquei em casa porque, estava chovendo.": ("comma_after_joint", "porque"),
    "Não sei onde esta o casaco.": ("esta_estar", "está"),
    "O chuveiro não da choque.": ("accent_in_context", "dá"),
    "Esse fogão da problema.": ("accent_in_context", "dá"),
    "Alguém pode me da uma ajuda?": ("lost_r", "dar"),
    "Se alguém puder me da uma ajuda, agradeço.": ("lost_r", "dar"),
    "Troquei o fio para não da choque.": ("lost_r", "dar"),
    "Assim o motor vai da problema.": ("lost_r", "dar"),
    "Não sei como faze isso.": ("lost_r", "fazer"),
    "Os livros do qual falei sumiram.": ("which_number", "dos quais"),
    "As casas na qual morei foram vendidas.": ("which_number", "nas quais"),
    "Segue algumas fotos da festa.": ("verb_first", "Seguem"),
    "Acontece esses problemas todo dia.": ("verb_first", "Acontecem"),
    "Os botões abre em duas partes.": ("subject_verb", "abrem"),
    "Abrimos um nova loja.": ("article_gender", "uma"),
    "Veja o indice do livro.": ("accent_in_context", "índice"),
    "O bilhete é valido por um mês.": ("accent_in_context", "válido"),
    "A caixa contem um relógio.": ("accent_in_context", "contém"),
    "O trem devera chegar às dez.": ("accent_in_context", "deverá"),
    "A minha camera quebrou.": ("accent_in_context", "câmera"),
    "Embora eu não acho bom, vou.": ("subjunctive", "ache"),
}
RIGHT = (
    "Mas, como eu disse, não moro lá.", "Não sei porque, mas o bolo murchou.", "Mas, ao chegar à porta, ele parou.", "Mas, voltando ao assunto: a festa foi boa.", "A frase tem o conectivo causal porque, a mais comum das ligações.", "Falta dizer o onde, o quê e o quando.", "Pois, senhores, é isso.",
    "Esta caixa contém um relógio.", "A caixa que está na mesa é esta aqui.", "O diretor da escola saiu.", "A luz da sala queimou.",
    "Os livros dos quais falei sumiram.", "Um dos livros do qual falei sumiu.", "Falta alguma cadeira.", "O filho dos vizinhos pode reclamar.",
    "Ele valida o bilhete na porta.", "O fiscal analise o caso amanhã.", "A mídia media o conflito.", "Conte as moedas que contem.",
    "É talvez preciso esperar.", "Ela perguntou e esta sorrindo respondeu.", "Na forma do art. 5º, o prazo corre.", "Esses vizinhos podem reclamar.",
)


class Clauses(unittest.TestCase):
    def test_each_slip_is_said(self):
        for text, (kind, form) in SLIPS.items():
            with self.subTest(text):
                self.assertIn((kind, form), [(d["type"], d.get("fix")) for d in diagnose(text, FORMAL)["diagnostics"]])

    def test_nothing_is_changed_alone(self):
        for text in SLIPS:
            with self.subTest(text):
                self.assertEqual({d["action"] for d in diagnose(text, FORMAL)["diagnostics"]}, {"suggest"})

    def test_right_sentences_are_left_alone(self):
        new = {kind for kind, _ in SLIPS.values()}
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([(d["type"], d["text"]) for d in diagnose(text, FORMAL)["diagnostics"] if d["type"] in new], [])


if __name__ == "__main__":
    unittest.main()
