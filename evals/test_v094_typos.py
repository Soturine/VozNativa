"""v0.94: what a reading of 120 real paragraphs showed that diagnose let through: accents of before 2009, slips of the fingers, "um requisição"."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from voznativa.diagnose import diagnose


def found(text: str, kind: str) -> list[tuple[str, str | None]]:
    return [(d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"] if d["type"] == kind]


class OldAccents(unittest.TestCase):
    def test_what_the_agreement_took_out(self):
        for text, pairs in {"A idéia é boa e a freqüência do vôo aumentou.": [("idéia", "ideia"), ("freqüência", "frequência"), ("vôo", "voo")], "Eles crêem no heróico capitão.": [("crêem", "creem"), ("heróico", "heroico")],
                            "O trem pára na vila.": [("pára", "para")], "Idéia aceita, comprei cinqüenta mudas.": [("Idéia", "Ideia"), ("cinqüenta", "cinquenta")]}.items():
            with self.subTest(text):
                self.assertEqual(found(text, "old_accent"), pairs)

    def test_what_kept_its_accent(self):
        for text in ("Os papéis e os anéis do herói estão no cofre.", "A chuva destrói a horta, e isso dói.", "El pingüino bilingüe vive en la isla.", "O senhor Müller chegou.", "Ella hontem viu a platéa do theatro e a pharmacia da villa, uma idéia antiga."):
            with self.subTest(text):
                self.assertEqual(found(text, "old_accent"), [])

    def test_nothing_is_changed_alone(self):
        self.assertTrue(all(d["action"] == "suggest" for d in diagnose("A idéia é boa.", {"register": {"value": "professional-formal"}})["diagnostics"]))


class ArticleGender(unittest.TestCase):
    def test_the_article_of_the_other_gender(self):
        for text, pair in {"Falta um resposta do cliente.": ("um", "uma"), "Tive uma problema no carro.": ("uma", "um"), "O nome está no tabela de preços.": ("no", "na"), "Fiz uma cadastro na loja.": ("uma", "um"),
                           "Perdi esse receita do bolo.": ("esse", "essa"), "O localização da loja mudou.": ("O", "A")}.items():
            with self.subTest(text):
                self.assertEqual(found(text, "article_gender"), [pair])

    def test_no_crase_before_a_masculine_noun(self):
        self.assertEqual([d["type"] for d in diagnose("Falou muito à respeito do bairro.")["diagnostics"]], ["male_crase"])

    def test_what_is_right(self):
        for text in ("Cada um consulta o médico que quiser.", "Este muda de cor quando chove.", "O seu seria mais barato.", "O jornal da Globo começou.", "O guarda chegou ao caixa do banco.", "O nome próprio cria uma dúvida.",
                     "Ele comprou o quebra-cabeça e um toca-discos.", "A moto e a foto sumiram.", "A que horas o consulta?", "Ela não tem problema nenhum, considerando a idade.", "Pintei a parede do laranja mais forte."):
            with self.subTest(text):
                self.assertEqual(found(text, "article_gender"), [])


class SlipsOfTheFingers(unittest.TestCase):
    def test_one_letter_out_of_place(self):
        for text, pairs in {"O tranporte atrasou e o arqiuvo sumiu.": [("tranporte", "transporte"), ("arqiuvo", "arquivo")],
                            "Falta o material distibuido ontem.": [("distibuido", "distribuído")],
                            "O menbro da diretoria não veio, infelizmete.": [("infelizmete", "infelizmente")],
                            "Isso não funcinou, diretamete parou.": [("funcinou", "funcionou"), ("diretamete", "diretamente")]}.items():
            with self.subTest(text):
                self.assertEqual([p for p in found(text, "typo") if p[0] != "menbro"], pairs)

    def test_real_words_that_look_like_another(self):
        for text in ("A cromite e o carbeno estão na lista.", "O programa imprime o que foi printado no console.", "Vamos reaplicar a regra e recarregar a página.",
                     "A muriçoca picou a gurizada na várzea.", "O autor cita a poiética e a enunciante.", "La compañía necesita caminar con esperanza y buscar el camino."):
            with self.subTest(text):
                self.assertEqual(found(text, "typo"), [])

    def test_between_two_likely_words_no_form_is_guessed(self):
        self.assertEqual(found("Olhe o ciculo no quadro.", "typo"), [])             # "ciclo" or "círculo"

    def test_a_run_of_letters_ends_at_once(self):
        self.assertEqual(found("O campo tem " + "ab" * 2500 + " dentro.", "typo"), [])

    def test_a_name_and_a_path_are_left_alone(self):
        self.assertEqual(found("Abra src/arqiuvo.txt e chame o Tranporte.", "typo"), [])

    def test_nothing_is_changed_alone(self):
        self.assertTrue(all(d["action"] == "suggest" for d in diagnose("O tranporte atrasou.", {"register": {"value": "professional-formal"}})["diagnostics"]))


if __name__ == "__main__":
    unittest.main()
