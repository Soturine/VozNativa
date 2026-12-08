"""v0.11 (V011-GAP-33, semantic reading of voznativa/data/ptbr_contextual.yml in the retrospective audit).

Correct Brazilian text was planned for an edit: "Fixe o aviso no mural" (the PT-BR verb fixar) was a
European-Portuguese marker; "Porto Alegre, RS" (the state) was chat orality in a formal register; and, in
the suite corpus, "plano Pro" (a product plan) and "pô-lo" (the verb pôr with a clitic) were speech orality.
The other reading is recognised by form: the PT-PT adjective "fixe" follows a copula or an intensifier and
is not followed by the verb's object; laughter "rs" and the contraction "pro" are lower case; the
interjection "pô" is never followed by a hyphen. Every rule has a control where the marker stays.
Sentences are invented for this test."""
import contextlib
import io
import json
import os
import tempfile
import unittest

from voznativa.cli import main


def findings(text: str, genre: str, kind: str) -> list[str]:
    path = os.path.join(tempfile.mkdtemp(), "t.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        main(["plan", path, "--genre", genre])
    plan = json.loads(out.getvalue())
    return [r["text"] for s in plan["sentences"] for r in s["reasons"] if r["id"] == kind]


class TheBrazilianReadingIsNotAFinding(unittest.TestCase):
    def test_defect_the_verb_fixar(self):
        for text in ("Fixe o aviso no mural da portaria antes das 18h.",
                     "Peça que o síndico fixe o cartaz na entrada do prédio.",
                     "Peça que fixe o cartaz na entrada do prédio."):
            self.assertEqual(findings(text, "corporate", "pt_pt_variant"), [], text)

    def test_defect_state_code_product_name_and_clitic(self):
        for text in ("A sede da empresa fica em Porto Alegre, RS, desde 1998.",
                     "Os participantes vieram de Porto Alegre (RS) e de Pelotas (RS).",
                     "Todos os participantes do plano Pro responderam ao questionário.",
                     "O autor pegou o livro e foi pô-lo na estante da biblioteca."):
            self.assertEqual(findings(text, "academic", "orality_in_formal"), [], text)


class TheMarkerStays(unittest.TestCase):
    def test_control_the_ptpt_adjective(self):
        for text, found in (("A festa foi muito fixe e todos gostaram.", "muito fixe"),
                            ("O concerto foi fixe.", "foi fixe"),
                            ("Que fixe! Amanhã vamos ao cinema.", "Que fixe")):
            self.assertIn(found, findings(text, "corporate", "pt_pt_variant"), text)

    def test_control_orality_in_a_formal_register(self):
        for text, found in (("Os participantes riram rs durante a entrevista.", "rs"),
                            ("Os dados foram enviados pro laboratório no mesmo dia.", "pro"),
                            ("Pô, os dados foram enviados no mesmo dia.", "Pô")):
            self.assertIn(found, findings(text, "academic", "orality_in_formal"), text)


if __name__ == "__main__":
    unittest.main()
