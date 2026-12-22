"""v0.20 M3: the plural-agreement false alarm read in the v0.19 conference, by position and closed class.

Shape from the published-text signals of L5 (docs/releases/v0.19/AUDIT.md), "tendo alguns assinalado"; every
sentence here is invented, in other domains. Defect tests fail on 0.19.0rc1; controls pass on both.
"""
import unittest

from voznativa.diagnose import diagnose
from voznativa.router import route


def plural(text):
    return [d["text"] for d in diagnose(text, route(text, genre="news"))["diagnostics"]
            if d["type"] == "plural_agreement"]


class PronounBeforeAParticiple(unittest.TestCase):
    def test_defect_the_subject_between_the_auxiliary_and_the_participle(self):
        for text in ("Os sócios gostaram da festa, tendo alguns elogiado a banda no fórum.",
                     "Quando o juiz apitou, haviam todos corrido para a área.",
                     "O clube premiou os atletas, tendo muitos escrito cartas de agradecimento.",
                     "Depois da reunião, tinham vários proposto uma nova data."):
            self.assertEqual(plural(text), [], text)

    def test_control_a_participle_ending_without_the_auxiliary_is_a_noun(self):
        for text, found in (("O relatório trouxe alguns resultado novos.", "alguns resultado"),
                            ("A prefeitura visitou vários mercado do bairro.", "vários mercado"),
                            ("O jornal ouviu muitos convidado da festa.", "muitos convidado")):
            self.assertEqual(plural(text), [found], text)

    def test_control_after_the_auxiliary_a_noun_with_another_ending_is_still_checked(self):
        self.assertEqual(plural("O museu tinha muitos quadro antigos."), ["muitos quadro"])


if __name__ == "__main__":
    unittest.main()
