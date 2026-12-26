"""v0.11 (V011-GAP-31, semantic reading of the marker data in the retrospective audit).

Single-word markers whose homograph never carries the marker's meaning were counted in every context:
"cálculo preciso" -> "cálculo exato" failed as a necessity removed (critical), "o segundo lugar" as a source
removed and "foi salvo" as an exception removed (major). The other reading is recognised by grammatical
context (determiner, copula, the verb's subject or complement), declared in ``homographs`` in the marker
data; every rule has a control where the word is the marker and the alert stays.

The first version also read "prova" and "causa" after a determiner as nouns. Listing every place the rule
fired on the suite corpus refuted it: "uma causa a outra" is the verb after the pronoun "uma", and "foi ela a
causa" is a noun that carries the causal meaning. Those two stay markers (known gap: "a prova do concurso"
still fails; the judge decides). Sentences are invented, except the two corpus controls."""
import unittest

from voznativa.compare import compare
from voznativa.signals import profile


def alerts(a, b):
    report = compare(a, b)
    return report["status"], {(i["code"], i["severity"]) for i in report["issues"] if i["severity"] != "info"}


class OtherReadingIsNotAMarker(unittest.TestCase):
    def test_defect_ordinal_after_a_determiner(self):
        self.assertEqual(alerts("O time ficou no segundo lugar do torneio.", "O time ficou na vice-liderança do torneio."),
                         ("no_deterministic_issues", set()))
        # suite corpus sentence; the paraphrase also raises an omission question, which is not this rule's
        found = alerts("As vendas cresceram no segundo semestre.", "As vendas cresceram de julho a dezembro.")[1]
        self.assertNotIn("attribution_changed", {code for code, _ in found})
        self.assertEqual(profile("As vendas cresceram no segundo semestre.")["attribution.source"], 0)

    def test_defect_adjective_preciso(self):
        for a, b in (("O cálculo da rota ficou preciso.", "O cálculo da rota ficou exato."),
                     ("Usamos um instrumento preciso e barato.", "Usamos um instrumento exato e barato.")):
            self.assertEqual(alerts(a, b), ("no_deterministic_issues", set()), a)

    def test_defect_participle_salvo(self):
        for a, b in (("O arquivo foi salvo na pasta de rede.", "O arquivo foi gravado na pasta de rede."),
                     ("As famílias estão a salvo.", "As famílias estão em segurança.")):
            self.assertEqual(alerts(a, b), ("no_deterministic_issues", set()), a)


class TheMarkerReadingStays(unittest.TestCase):
    def test_nouns_that_can_carry_the_meaning_stay_markers(self):
        # suite corpus: the first version of the rule dropped both
        self.assertEqual(profile("não dá para afirmar que uma causa a outra.")["causality.causal"], 1)
        self.assertEqual(profile("não dá para afirmar que foi ela a causa.")["causality.causal"], 1)
        self.assertEqual(profile("A prova de que o réu mentiu está no laudo.")["modality.certainty"], 1)
        # the known gap of v0.11, closed in v0.39 (C9): the exam sense is a question, not a refusal
        self.assertEqual(alerts("A prova do concurso será aplicada na sexta.",
                                "O exame do concurso será aplicado na sexta.")[0], "review_required")
        self.assertEqual(alerts("A prova de que o réu mentiu está no laudo.",
                                "A frase de que o réu mentiu está no laudo.")[0], "fail")

    def test_control_verbs_keep_their_critical_alert(self):
        for a, b, code in (("O laudo prova que houve falha.", "O laudo mostra que houve falha.", "modality_changed"),
                           ("Isso prova que houve falha.", "Isso mostra que houve falha.", "modality_changed"),
                           ("O vírus causa febre alta.", "O vírus vem com febre alta.", "causality_changed"),
                           ("Isso causa febre alta.", "Isso vem com febre alta.", "causality_changed"),
                           ("Atrasou por causa da chuva.", "Atrasou com a chuva.", "causality_changed")):
            status, found = alerts(a, b)
            self.assertEqual(status, "fail", a)
            self.assertIn((code, "critical"), found, a)

    def test_control_preciso_as_the_verb(self):
        for a, b in (("Preciso enviar o relatório hoje.", "Quero enviar o relatório hoje."),
                     ("Eu preciso.", "Eu quero."),
                     ("Amanhã preciso de ajuda.", "Amanhã quero ajuda."),
                     ("Ainda preciso que você assine.", "Ainda quero que você assine."),
                     # real output (live T02): impersonal "ser preciso" + a short infinitive ("ir") is necessity;
                     # the first version of the rule read it as the adjective
                     ("Era preciso ir com ele.", "Era bom ir com ele."),
                     ("Seria preciso ver o laudo.", "Seria bom ver o laudo.")):
            status, found = alerts(a, b)
            self.assertEqual(status, "fail", a)
            self.assertIn(("modality_changed", "critical"), found, a)

    def test_control_source_and_exception_keep_their_review(self):
        self.assertIn(("attribution_changed", "major"),
                      alerts("Segundo o IBGE, o desemprego caiu.", "O IBGE mediu queda do desemprego.")[1])
        self.assertIn(("condition_changed", "major"), alerts("Todos entram, salvo os menores.", "Todos entram.")[1])

    def test_phrases_are_matched_before_the_homograph_rule(self):
        self.assertEqual(profile("É preciso enviar o laudo.")["modality.necessity"], 1)
        self.assertEqual(profile("Todos entram, salvo se chover.")["condition.conditional"], 1)
        self.assertEqual(profile("Atrasou por causa da chuva.")["causality.causal"], 1)

    def test_a_determiner_after_a_sentence_break_is_not_read_across_it(self):
        # the previous token belongs to another sentence: "...o. Segundo o IBGE" is the source, not an ordinal
        self.assertEqual(profile("O índice usado foi o. Segundo o IBGE, o desemprego caiu.")["attribution.source"], 1)
        self.assertEqual(profile("O índice usado foi o segundo.")["attribution.source"], 0)


if __name__ == "__main__":
    unittest.main()
