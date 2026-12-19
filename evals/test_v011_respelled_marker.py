"""V011-GAP-36: a modal marker added only by respelling or swapping one source word (v0.12 VN12-02).

Prospective P21 ("corrija só erros de escrita"): correcting "concerteza" -> "com certeza" and "pudé" -> "puder"
read as a certainty and a possibility marker added (critical), and the engine returned the original. The
v0.11 fix (every added modal marker a question) broke the frozen development case mod-006 ("suporta" ->
"provavelmente suporta", which must fail) and was reverted in c9b729c, leaving the false block pinned here
as a known limitation.

v0.12 (hypothesis frozen in docs/releases/v0.12/PLAN.md before measuring): the difference is objective. In
P21 each new marker stands exactly where one source word stood (a **replacement**); in mod-006 and in every
control below no source word stood there (an **insertion**). A replacement becomes a question (``major``,
``review_required`` without a judge, never an acceptance); an insertion and a removal stay critical. No
list, no distance threshold. Capability tests: any mechanism with the same outcomes passes.

The first test is the v0.11 limitation inverted, as its docstring asked; the other two are unchanged."""
import unittest

from voznativa.compare import compare

ORIGINAL = ("Gente, amanhã a reunião do condomínio vai ser as 19h no salão de festas. Quem não pudé ir manda "
            "procuração pro síndico, tá? Ah, e concerteza vai ter votação da obra da garagem, entaõ é importante "
            "ir. Qualquer coisa me chama aqui.")
CORRECTED = ("Gente, amanhã a reunião do condomínio vai ser às 19h no salão de festas. Quem não puder ir manda "
             "procuração pro síndico, tá? Ah, e com certeza vai ter votação da obra da garagem, então é "
             "importante ir. Qualquer coisa me chama aqui.")
SOURCE = "A obra vai terminar em março, segundo o síndico."


def modal_issues(original, candidate):
    return [i for i in compare(original, candidate)["issues"] if i["code"] == "modality_changed"]


class AddedModality(unittest.TestCase):
    def test_a_spelling_correction_of_a_modal_word_is_a_question_not_a_failure(self):
        report = compare(ORIGINAL, CORRECTED)
        self.assertEqual(report["status"], "review_required")
        issues = modal_issues(ORIGINAL, CORRECTED)
        self.assertTrue(issues)
        self.assertTrue(all(i["severity"] == "major" and i.get("rewording") == "word_replaced_by_marker"
                            for i in issues))

    def test_an_inserted_modal_marker_is_never_a_silent_pass(self):
        for candidate in ("A obra com certeza vai terminar em março, segundo o síndico.",
                          "A obra certamente vai terminar em março, segundo o síndico.",
                          "A obra talvez termine em março, segundo o síndico."):
            with self.subTest(candidate=candidate):
                self.assertEqual(compare(SOURCE, candidate)["status"], "fail")

    def test_a_removed_modal_marker_fails(self):
        for source, candidate in (("A obra talvez termine em março.", "A obra termina em março."),
                                  ("A obra certamente termina em março.", "A obra termina em março."),
                                  ("O síndico deve convocar a reunião.", "O síndico convoca a reunião.")):
            with self.subTest(source=source):
                self.assertEqual(compare(source, candidate)["status"], "fail")


class ReplacementIsNeverAcceptance(unittest.TestCase):
    """Contrasting controls (v0.12): what the replacement rule must not open."""

    def test_the_frozen_insertion_case_still_fails(self):
        self.assertEqual(compare("O serviço suporta 25 requisições por segundo.",
                                 "O serviço provavelmente suporta 25 requisições por segundo.")["status"], "fail")

    def test_a_common_word_replaced_by_a_modal_is_a_question_never_green(self):
        # "vai" -> "deve" can add obligation: the cost of the rule is a question instead of a failure.
        for source, candidate in (("A obra vai terminar em março.", "A obra deve terminar em março."),
                                  ("O prazo acaba amanhã.", "O prazo talvez amanhã.")):
            with self.subTest(candidate=candidate):
                self.assertIn(compare(source, candidate)["status"], ("review_required", "fail"))

    def test_a_marker_replacing_another_marker_stays_critical(self):
        issues = modal_issues("O relatório comprova a fraude.", "O relatório talvez indique a fraude.")
        self.assertTrue(any(i["severity"] == "critical" for i in issues))

    def test_a_modal_word_swapped_for_another_keeps_the_added_one_critical(self):
        # "pode" -> "deve": the new necessity stands where a marker stood; that is not a respelling.
        issues = modal_issues("O síndico pode convocar a reunião.", "O síndico deve convocar a reunião.")
        added = [i for i in issues if i.get("label") == "modality.necessity"]
        self.assertTrue(added and all(i["severity"] == "critical" for i in added))

    def test_the_same_marker_also_added_in_a_new_sentence_stays_critical(self):
        issues = modal_issues("Ah, e concerteza vai ter votação da obra.",
                              "Ah, e com certeza vai ter votação da obra. Com certeza chove no sábado de manhã cedo.")
        self.assertTrue(any(i["severity"] == "critical" and i.get("label") == "modality.certainty" for i in issues))

    def test_the_rule_is_only_for_modality(self):
        issues = [i for i in compare("A obra vai terminar em março.", "A obra não terminar em março.")["issues"]
                  if i["code"] == "negation_changed"]
        self.assertTrue(issues and all(i["severity"] == "critical" for i in issues))

    def test_a_replacement_beside_an_insertion_stays_critical(self):
        source = "Ah, e concerteza vai ter votação. A obra termina em março."
        candidate = "Ah, e com certeza vai ter votação. A obra provavelmente termina em março."
        self.assertEqual(compare(source, candidate)["status"], "fail")


if __name__ == "__main__":
    unittest.main()
