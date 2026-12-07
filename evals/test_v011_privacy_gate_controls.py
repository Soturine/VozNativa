"""v0.11 audit (second addendum, item 7): synthetic leak controls for the pre-push privacy gate.

A scratch run of 17 controls (docs/releases/v0.11/AUDIT.md, A-10) found what the gate missed: a CPF or a
phone number (no Brazilian personal-identifier rule), the whole private document in base64, and a
hyphenated identifier ("LT-2291-B"). A light paraphrase and the document's sha256 also pass; those are
recorded limits, not fixed here (a five-word overlap cannot see a paraphrase; a hash is a fingerprint).

Everything is synthetic. Identifier-shaped strings are built at run time, so this file itself carries
none (the gate audits the repository's own commits).
"""
import base64
import unittest

from evals.test_v09_privacy_gate import PRIVATE, PrivacyGate

LOTE = "LT" + "-" + "2291" + "-B"


class Controls(PrivacyGate):
    def setUp(self):
        super().setUp()
        self.private.write_text(PRIVATE + f" O laudo {LOTE} recomenda trocar o sistema.", encoding="utf-8")

    def test_cpf_is_caught(self):
        cpf = "123" + "." + "456" + "." + "789" + "-" + "09"
        self._commit("x.md", f"titular: {cpf}\n")
        code, report = self._report()
        self.assertEqual(code, 1)
        self.assertIn("personal_ids", report["findings"])
        self.assertNotIn(cpf, str(report["findings"]))        # reported, not echoed

    def test_cnpj_and_phone_are_caught(self):
        cnpj = "12" + "." + "345" + "." + "678" + "/" + "0001" + "-" + "95"
        phone = "(67) " + "99876" + "-" + "5432"
        self._commit("x.md", f"empresa {cnpj}, fone {phone}\n")
        code, report = self._report()
        self.assertEqual(code, 1)
        self.assertEqual(report["findings"]["personal_ids"][0]["count"], 2)

    def test_version_numbers_and_dates_are_not_personal_ids(self):
        self._commit("x.md", "versão 1.2.3, prazo 12/05/2026, 3.353 sacas, art. 26 § 1º\n")
        self.assertEqual(self._run(), 0)

    def test_private_document_in_base64_is_caught(self):
        blob = base64.b64encode(self.private.read_text(encoding="utf-8").encode("utf-8")).decode()
        self._commit("blob.txt", f"payload = '{blob}'\n")
        code, report = self._report()
        self.assertEqual(code, 1)
        self.assertIn("private_5grams", report["findings"])

    def test_hyphenated_identifier_is_caught_without_being_echoed(self):
        self._commit("x.md", f"ver laudo {LOTE}\n")
        code, report = self._report()
        self.assertEqual(code, 1)
        self.assertIn("private_tokens", report["findings"])
        self.assertNotIn(LOTE, str(report["findings"]))

    def test_unrelated_base64_is_not_a_finding(self):
        blob = base64.b64encode(("texto qualquer sem relação " * 10).encode()).decode()
        self._commit("blob.txt", f"payload = '{blob}'\n")
        self.assertEqual(self._run(), 0)


# Controls also inherits the v0.9 cases and reruns them against this private document; the module-level
# name is removed so the v0.9 class is not collected a second time from here.
del PrivacyGate

if __name__ == "__main__":
    unittest.main()
