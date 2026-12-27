"""v0.53: in a requested cut, a new name fails for itself, when nothing in the source explains it, and no longer makes a failure of all that was left out."""
import unittest

from voznativa.compare import compare
from voznativa.plain import page

NEWS = ("O Conselho Nacional de Pesca aprovou na quinta-feira o plano de manejo da lagoa Mirim, no Rio Grande do Sul. "
        "Segundo a relatora, Marta Queiroz, 1.250 famílias dependem da lagoa. Os deputados estaduais ainda vão votar o texto no plenário. "
        "O presidente da colônia, Osvaldo Brandão, disse que o defeso de 2023 durou 90 dias e pediu ajuda ao Banco do Povo.")


def failures(short, source=NEWS):
    return sorted((i["code"], i.get("text")) for i in compare(source, short, omission_allowed=True)["issues"] if i["severity"] == "critical")


class NewNamesInARequestedCut(unittest.TestCase):
    def test_a_name_the_source_explains_fails_nothing(self):
        for short in ("O CNP aprovou o plano de manejo da lagoa Mirim, da qual dependem 1.250 famílias.",
                      "O Conselho Nacional de Pesca aprovou o plano de manejo da lagoa Mirim (RS).",
                      "O plano de manejo da lagoa Mirim foi aprovado e segue para a Assembleia de Deputados.".replace("Assembleia de ", ""),
                      "AVISO\n\nO plano de manejo da lagoa Mirim foi aprovado.\n\nAssociação de Moradores"):
            with self.subTest(short):
                self.assertEqual(failures(short), [])

    def test_a_name_from_nowhere_is_the_failure(self):
        report = compare(NEWS, "O Conselho aprovou o plano da lagoa Mirim. A relatora, Joana Queiroz, disse que 1.250 famílias dependem dela.", omission_allowed=True)
        self.assertEqual([(i["code"], i["text"]) for i in report["issues"] if i["severity"] == "critical"], [("span_added", "Joana")])
        self.assertIn("Joana", page(report).split("Releia")[0])

    def test_what_only_looks_like_an_explanation(self):
        for short, name in (("O Conape aprovou o plano da lagoa Mirim, da qual dependem 1.250 famílias.", "Conape"),        # beside "Conapam", another body
                            ("O deputado Osvaldo Brandão (PL-SP) pediu ajuda para a lagoa Mirim.", "SP")):              # "Silva (PL-PB)" spells it
            source = NEWS.replace("O Conselho Nacional de Pesca", "O Conapam").replace("Osvaldo Brandão", "Osvaldo Brandão Silva (PL-PB)")
            with self.subTest(name):
                self.assertIn(("span_added", name), failures(short, source))

    def test_a_name_of_the_source_in_the_place_of_another(self):
        source = NEWS + " O texto foi aprovado na Câmara por unanimidade, e um senador pediu vista do relatório."
        self.assertIn(("span_missing", "Câmara"), failures("O texto foi aprovado no Senado por unanimidade.", source))

    def test_a_number_that_changed_is_still_a_failure(self):
        self.assertIn(("span_added", "1.350"), failures("O CNP aprovou o plano da lagoa Mirim, da qual dependem 1.350 famílias."))

    def test_nothing_changes_without_a_requested_cut(self):
        self.assertIn("span_missing", [i["code"] for i in compare(NEWS, "O CNP aprovou o plano de manejo da lagoa Mirim.")["issues"] if i["severity"] == "critical"])


if __name__ == "__main__":
    unittest.main()
