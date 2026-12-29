"""v0.82: an accused person called guilty, and the suspicions of the original on the page the agent reads."""
import unittest

from voznativa.compare import compare
from voznativa.plain import page

ACCUSED = "O tesoureiro do clube é acusado de desviar dinheiro da reforma. A assembleia será em maio."


def found(before, after, cut=False):
    return [(i["code"], i["severity"]) for i in compare(before, after, omission_allowed=cut)["issues"] if i["code"] == "accusation_settled"]


class AccusedIsNotGuilty(unittest.TestCase):
    def test_guilty_and_condemned_fail_with_and_without_a_cut(self):
        for after in ("O tesoureiro do clube é culpado de desviar dinheiro da reforma.", "O tesoureiro do clube foi condenado por desviar dinheiro da reforma."):
            for text, cut in ((after, True), (after + " A assembleia será em maio.", False)):
                with self.subTest(text=text, cut=cut):
                    self.assertEqual(found(ACCUSED, text, cut), [("accusation_settled", "critical")])
                    self.assertEqual(compare(ACCUSED, text, omission_allowed=cut)["status"], "fail")

    def test_the_page_shows_what_the_original_only_suspects(self):
        for before, after in (
            (ACCUSED, "O tesoureiro do clube desviou dinheiro da reforma."),
            ("O suposto desvio de verba ocorreu em 2013, na capital. O museu abriu em maio.", "O desvio de verba ocorreu em 2013."),
            ("A gerente teria vendido ingressos falsos na porta do teatro. O museu abriu em maio.", "A gerente vendeu ingressos falsos."),
        ):
            with self.subTest(after=after):
                report = compare(before, after, omission_allowed=True)
                self.assertEqual([c["sentence"] for c in report["open_claims"]], [before.split(". ")[0] + "."])
                self.assertIn("ache no texto a que diz a mesma coisa. Se ela conta como fato certo", page(report, True))

    def test_the_list_only_comes_with_a_requested_cut_and_a_shared_subject(self):
        self.assertNotIn("open_claims", compare(ACCUSED, "O tesoureiro do clube desviou dinheiro da reforma. A assembleia será em maio."))
        self.assertNotIn("open_claims", compare(ACCUSED, "A assembleia será em maio.", omission_allowed=True))
        self.assertNotIn("open_claims", compare("O museu abriu em maio, com festa na praça.", "O museu abriu em maio.", omission_allowed=True))

    def test_a_long_sentence_is_cut_around_the_word(self):
        long = "O tesoureiro do clube, que mora na capital desde menino e já foi goleiro, padeiro, vendedor de redes, professor de dança e presidente da associação de criadores de canários do bairro, é suspeito de furto. Fim."
        self.assertIn("suspeito", page(compare(long, "O tesoureiro do clube furtou.", omission_allowed=True), True).split("não mexa:")[1])

    def test_called_a_criminal(self):
        self.assertEqual(found("O suspeito foi preso ontem no porto.", "O bandido foi preso ontem no porto."), [("accusation_settled", "major")])

    def test_silent_while_the_reader_still_knows_it_is_open(self):
        for before, after in (
            (ACCUSED, "O tesoureiro do clube é suspeito de desviar dinheiro da reforma."),
            (ACCUSED, "Segundo a denúncia, o tesoureiro do clube desviou dinheiro da reforma."),
            (ACCUSED, "O tesoureiro do clube teria desviado dinheiro da reforma."),
            (ACCUSED, "O tesoureiro do clube pode ser condenado por desviar dinheiro da reforma."),
            (ACCUSED, "O tesoureiro do clube nega ter desviado dinheiro da reforma."),
            ("O fornecedor está sob investigação por suposta fraude na merenda.", "O fornecedor está sob investigação por fraude na merenda."),
            ("O prefeito foi acusado pelo Ministério Público de fraudar a licitação.", "O Ministério Público acusa o prefeito de fraudar a licitação."),
            ("O caso foi denunciado por sua filha, Rita.", "A filha dele, Rita, contou o caso."),
            ("A auditora tinha alegado que a rede parou na terça.", "A rede parou na terça, contou a auditora."),
        ):
            with self.subTest(after=after):
                self.assertEqual(found(before, after, True), [])

    def test_silent_when_the_original_settles_it(self):
        for before, after in (
            ("Ivo era suspeito de furto. Em maio, Ivo foi condenado por furto de bicicletas.", "Ivo foi condenado por furto de bicicletas em maio."),
            ("O suposto incêndio criminoso assustou o bairro. O incêndio destruiu três casas.", "O incêndio destruiu três casas do bairro."),
            ("O museu abriu em maio.", "O museu, culpado pelo barulho, abriu em maio."),
        ):
            with self.subTest(after=after):
                self.assertEqual(found(before, after, True), [])

    def test_the_page_says_it_in_plain_words(self):
        said = page(compare(ACCUSED, "O tesoureiro do clube é culpado de desviar dinheiro da reforma.", omission_allowed=True), True)
        self.assertIn("\"acusado\" virou \"culpado\": quem é acusado ainda não foi condenado", said)


if __name__ == "__main__":
    unittest.main()
