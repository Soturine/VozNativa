"""v0.52: in a requested cut, a claim of the source turned into its contrary is a failure even when the count of "não" does not show it."""
import unittest

from voznativa.compare import compare
from voznativa.plain import page

NEWS = ("A cooperativa de ceramistas do vale abriu um segundo forno em agosto. A presidente disse que será necessário contratar três aprendizes até o fim do ano. "
        "O sindicato não participou da reunião e não quis comentar o plano. As peças grandes não podem ir ao forno antigo. "
        "O atraso das entregas está ligado à falta de argila na região, segundo a cooperativa. "
        "Os compradores evitam encomendar jarros altos no inverno. A prefeitura não confirmou se vai financiar a estrada nova.")


def found(short, source=NEWS):
    return [i["code"] for i in compare(source, short, omission_allowed=True)["issues"] if i["code"] in ("claim_denied", "denial_dropped")]


class ClaimsTurnedIntoTheirContrary(unittest.TestCase):
    def test_a_denial_hidden_by_the_ones_that_were_cut(self):
        for short in ("A cooperativa abriu um segundo forno. A presidente disse que não será necessário contratar três aprendizes.",
                      "A cooperativa de ceramistas do vale não abriu um segundo forno em agosto.",
                      "A presidente negou que será necessário contratar três aprendizes.",
                      "O atraso das entregas não tem relação com a falta de argila na região."):
            with self.subTest(short):
                report = compare(NEWS, short, omission_allowed=True)
                # v0.83: the sentence that is the same but for the "não" fails; said in other words, the reader decides, with the two side by side
                same = "negou que" not in short and "não tem relação" not in short
                self.assertEqual((found(short), report["status"]), (["claim_denied"], "fail" if same else "review_required"))
                self.assertIn("Decida primeiro" if not same else "nega o que o original afirma", page(report, True))

    def test_a_denial_that_is_gone(self):
        for short in ("A cooperativa abriu um segundo forno, e as peças grandes podem ir ao forno antigo.",
                      "A cooperativa abriu um forno. A prefeitura confirmou que vai financiar a estrada nova."):
            with self.subTest(short):
                self.assertEqual(found(short), ["denial_dropped"])

    def test_what_the_source_says_is_left_in_peace(self):
        for short in ("A cooperativa abriu um segundo forno e vai contratar três aprendizes.",
                      "As peças grandes não podem ir ao forno antigo, e o sindicato não quis comentar o plano.",
                      "O sindicato se recusou a comentar o plano.",
                      "Os compradores não costumam encomendar jarros altos no inverno.",
                      "A cooperativa abriu não só um segundo forno em agosto: será necessário contratar três aprendizes."):
            with self.subTest(short):
                self.assertEqual(found(short), [])

    def test_a_source_that_both_states_and_denies_decides_nothing(self):
        source = NEWS + " Já o tesoureiro disse que não será necessário contratar três aprendizes."
        self.assertEqual(found("O tesoureiro disse que não será necessário contratar três aprendizes.", source), [])

    def test_only_when_a_cut_was_asked_for(self):
        report = compare(NEWS, "A cooperativa de ceramistas do vale não abriu um segundo forno em agosto.")
        self.assertNotIn("claim_denied", [i["code"] for i in report["issues"]])

    def test_the_plain_page_says_it_in_portuguese(self):
        said = page(compare(NEWS, "A presidente disse que não será necessário contratar três aprendizes.", omission_allowed=True))
        self.assertIn("nega o que o original afirma", said)


if __name__ == "__main__":
    unittest.main()
