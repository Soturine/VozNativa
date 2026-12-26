"""v0.39 (C8): asking for a referent by one of its forms ("macaxeira") read as "no evidence there"; it is a name the atlas does not have."""
import unittest

from voznativa.atlas import suggest


class UnknownReferent(unittest.TestCase):
    def said(self, referent, place="Recife"):
        s = suggest(referent, place)
        self.assertEqual((s["status"], s["form"]), ("abstain", None))
        return s["reasons"]

    def test_a_form_given_as_a_referent_is_sent_to_its_referents(self):
        first = self.said("macaxeira")[0]
        self.assertIn("is a form, not a referent", first)
        self.assertIn("mandioca-mansa", first)

    def test_a_name_the_atlas_does_not_have_is_not_reported_as_missing_evidence(self):
        reasons = self.said("xyz")
        self.assertIn("no referent called 'xyz'", reasons[0])
        self.assertIn("atlas coverage", reasons[0])
        self.assertFalse(any("E2+" in r for r in reasons))

    def test_a_known_referent_keeps_the_old_answer(self):
        reasons = self.said("mandioca")
        self.assertFalse(any("called" in r or "is a form" in r for r in reasons))
        self.assertTrue(any("E2+" in r for r in reasons))


if __name__ == "__main__":
    unittest.main()
