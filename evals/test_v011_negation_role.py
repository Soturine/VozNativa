"""v0.11: "Não, espere." (an answer, then a request) and "Não espere." (do not wait) have the same
negation count; no check saw the change, in v0.10.5 or before this test. Contrast pairs, synthetic."""
import unittest

from voznativa.compare import compare


def codes(original, candidate):
    return [(i["code"], i["severity"]) for i in compare(original, candidate)["issues"]
            if i["code"] == "negation_role_changed"]


class NegationRole(unittest.TestCase):
    def test_answer_becomes_negation_of_the_verb(self):
        self.assertEqual(codes("Não, espere aqui.", "Não espere aqui."), [("negation_role_changed", "major")])

    def test_negation_of_the_verb_becomes_an_answer(self):
        self.assertEqual(codes("Não assine agora.", "Não, assine agora."), [("negation_role_changed", "major")])

    def test_unaccented_informal_writing_counts_too(self):
        self.assertEqual(codes("nao, pode entrar", "nao pode entrar"), [("negation_role_changed", "major")])

    def test_same_roles_with_other_punctuation_is_quiet(self):
        self.assertEqual(codes("Não, ela não vendeu a casa.", "Não. Ela não vendeu a casa."), [])
        self.assertEqual(codes("Ele disse que não.", "Ele respondeu que não."), [])
        self.assertEqual(codes("Não sei se vou.", "Não sei se irei."), [])

    def test_a_count_change_is_left_to_the_negation_check(self):
        self.assertEqual(codes("Não, não assine agora.", "Não assine agora."), [])
        self.assertTrue(any(i["code"] == "negation_changed"
                            for i in compare("Não, não assine agora.", "Não assine agora.")["issues"]))


if __name__ == "__main__":
    unittest.main()
