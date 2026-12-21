"""Open genre catalogue: any genre named in free text, conventions by resemblance (v0.14, B3).

Not a closed enum: the tests check that a genre the catalogue never listed still gets a useful answer, that a
hybrid returns more than one convention, that theme and audience after "sobre"/"para" are not read as genre,
and that a shared adjective is not a resemblance. The catalogue is reference material, never a gate.
"""
import unittest

from voznativa import genres


class Resolve(unittest.TestCase):
    def ids(self, text):
        return [m["id"] for m in genres.resolve(text)["matches"]]

    def test_named_genres(self):
        for text, expected in (("crônica de humor", "cronica"), ("artigo de opinião", "opiniao"),
                               ("artigo científico", "artigo-cientifico"), ("ata de condomínio", "ata-relatorio"),
                               ("soneto", "poesia"), ("README", "documentacao-tecnica"),
                               ("mensagem de WhatsApp", "mensagem-curta"), ("depoimento", "fala-transcrita")):
            with self.subTest(text=text):
                self.assertEqual(self.ids(text)[0], expected)

    def test_theme_and_audience_are_not_genre(self):
        self.assertEqual(self.ids("notícia sobre poesia"), ["noticia"])
        self.assertEqual(self.ids("crônica para newsletter de empresa")[0], "cronica")

    def test_hybrid_returns_several_conventions(self):
        result = genres.resolve("roteiro de podcast")
        self.assertIn(result["status"], ("hybrid", "ambiguous"))
        self.assertGreaterEqual(len(result["matches"]), 2)
        self.assertIn("strictest fidelity", result["reason"])

    def test_unlisted_genre_gets_the_generic_path(self):
        result = genres.resolve("zine experimental")
        self.assertEqual((result["status"], result["matches"]), ("unknown", []))
        self.assertIn("generic path", result["reason"])
        self.assertTrue(result["generic"]["keep"])

    def test_head_word_resemblance(self):
        self.assertEqual(self.ids("relatório de obra")[0], "ata-relatorio")

    def test_every_entry_says_what_to_keep_and_what_is_legitimate(self):
        for e in genres.catalogue()["entries"]:
            with self.subTest(entry=e["id"]):
                self.assertTrue(e["keep"] and e["legitimate"] and e["risks"] and e["fidelity"])

    def test_catalogue_is_reference_not_rule(self):
        result = genres.resolve("notícia")
        self.assertIn("not a rule", result["note"])
        self.assertEqual(result["evidence_level"], "E1")


if __name__ == "__main__":
    unittest.main()
