"""v0.98: what was left of the wrong warnings in scientific articles, each beside a slip that must go on being said. Every sentence was made up."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from voznativa.diagnose import diagnose  # noqa: E402

FORMAL = {"register": {"value": "professional-formal"}}
FILLER = "O estudo descreve a pesca artesanal na foz do rio e compara os registros de duas décadas de coleta. " * 40


def types(text: str, whole: bool = True) -> list[str]:
    return [d["type"] for d in diagnose((FILLER if whole else "") + "\n\n" + text, FORMAL)["diagnostics"] if d["type"] != "repeated_sentence"]


class WhoWasInterviewed(unittest.TestCase):
    def test_one_answer_after_the_other(self):
        said = "Precisamos de barcos novos para a pesca (E4). Na medida que chega a cheia, o peixe some (E5). Falta gelo no porto (E6)."
        self.assertEqual(types(said), [])
        self.assertIn("connective", types("Na medida que chega a cheia, o peixe some do rio."))

    def test_somebody_said(self):
        self.assertNotIn("ter_existential", types("Segundo a pescadora: Nós temos uma associação. Tem aqueles que não vão."))

    def test_the_questions_that_were_asked(self):
        self.assertNotIn("pronoun_place", types("As perguntas eram: Você pescou hoje? Me mostre a rede."))


class OtherTimesAndTongues(unittest.TestCase):
    def test_a_book_copied_without_quotation_marks(self):
        self.assertEqual(types("Diz o cronista que os canaes eram peor caminho do que os trilhos, e que a historia do porto ha de contal-os todos."), [])

    def test_latin_and_greek(self):
        for text in ("A prisão é a ultima ratio do sistema.", "O autor cita a historia magistra vitae.", "A imagem vem do ponere ante oculos da retórica."):
            with self.subTest(text):
                self.assertNotIn("missing_accent", types(text))
        self.assertIn("missing_accent", types("Falta contar a ultima viagem do barco."))


class TheSentence(unittest.TestCase):
    def test_right_as_they_are(self):
        for text in ("Uma parte dos pescadores as pratica.", "Ela os ilustra, os forma e é formada por eles.", "O rio reflete a vila, mas também o influencia.",
                     "A amostra tem oito taxa válidos.", "Zero significava nenhum incômodo e dez incômodo severo.", "A criança chama o cão de au au.",
                     "É melhor para cada ser ser o que ele é.", "Ela toma suas decisões influenciada pela maré.", "Isso ocorre devido a junção das margens não permitirem o fluxo.",
                     "O nível foi classificado em baixo, moderado e alto."):
            with self.subTest(text):
                self.assertEqual(types(text), [])

    def test_the_slips_beside_them(self):
        for text, kind in {"Falta descrever as pratica do porto.": "plural_agreement", "Falta a influencia do rio.": "accent_in_context", "Vimos dez barco no porto.": "number_noun",
                           "O barco barco afundou.": "repeated_word", "É possível aplicar os conceitos desenvolvido por eles.": "same_plural", "O atraso foi devido a forma do casco.": "singular_crase",
                           "O barco ficou em baixo da ponte.": "connective"}.items():
            with self.subTest(text):
                self.assertIn(kind, types(text))

    def test_what_its_own_reading_showed(self):
        for text in ("O modelo especifica exatamente como as redes diferem.", "O preço que não se pode nem se quer mais controlar subiu.", "A cooperativa não suplica grandes favores.",
                     "O direito depende da ideologia que a legitima.", "Caso é, que a maré mostra a vida do porto.", "Compararam as medidas pré versus pós-operatórias.",
                     "A diferença entre as respostas pré e pós esteve no fôlego.", "As falas não foram material de análise neste texto.", "Elas não são resultados de acordos entre os barcos.",
                     "Além do que, as crianças exigiam cuidados.", "Os sistemas vivos ou não apresentam-se complexos.", "Mais importante que as instalações foi a equipe do porto.",
                     "O projeto somado às minhas experiência e formação ajudou."):
            with self.subTest(text):
                self.assertEqual(types(text), [])
        for text, kind in {"Falta uma rede especifica para o camarão.": "accent_in_context", "O mestre nem se quer respondeu.": "connective", "Disse que a ultima viagem durou um mês.": "missing_accent",
                           "Os sistemas que apresentam-se complexos falham.": "pronoun_place", "O projeto fala das minhas experiência no porto.": "plural_agreement"}.items():
            with self.subTest(text):
                self.assertIn(kind, types(text))

    def test_the_form_of_brazil(self):
        from voznativa import typos
        self.assertEqual([typos.meant(w) for w in ("autonôma", "economíco", "cerámica")], ["autônoma", "econômico", "cerâmica"])


if __name__ == "__main__":
    unittest.main()
