"""v0.11 (V011-GAP-27): a short sentence removed between two sentences kept word for word was a false green.

Found by the planted control of the fresh alert labelling: the generic "remove the middle sentence" operator removed
a four-word imperative with two content stems from a dialogue and the gate said ``no_deterministic_issues``. The structural check
(``sentence_dropped``: both neighbours kept verbatim and now adjacent) never ran, because the coverage loop skips
sentences with fewer than ``MIN_STEMS_FOR_COVERAGE`` content stems before reaching it. The structural check needs no
content words: it rests on the neighbours. Texts built for the test.
"""
import unittest

from voznativa.compare import compare

TEXT = ("O técnico chegou cedo e abriu o quadro de luz do prédio. Leia com calma. "
        "Depois ele trocou o disjuntor queimado e testou as tomadas.")


def codes(original, candidate):
    return {i["code"]: i["severity"] for i in compare(original, candidate)["issues"]}


class ShortSentenceDropped(unittest.TestCase):
    def test_a_short_sentence_removed_between_kept_neighbours_is_seen(self):
        candidate = TEXT.replace("Leia com calma. ", "")
        self.assertEqual(codes(TEXT, candidate).get("sentence_dropped"), "major")
        self.assertEqual(compare(TEXT, candidate)["status"], "review_required")

    def test_the_same_in_a_dialogue_with_line_breaks(self):
        original = "- Pode ser, respondeu ele.\n\n- Abra o caderno. Olhe bem no livro. Procure, disse o outro.\n\nE foi."
        candidate = "- Pode ser, respondeu ele.\n\n- Abra o caderno. Procure, disse o outro.\n\nE foi."
        self.assertIn("sentence_dropped", codes(original, candidate))

    def test_a_sentence_at_the_edge_of_a_dialogue_turn(self):
        # its neighbours are in two different turns; the dialogue dash between them is not a word
        original = ("- Espere aqui, pediu ela. Eu volto logo.\n\n- Conte as caixas da sala. Anote tudo no caderno. "
                    "Depois me avise, disse ele.")
        candidate = "- Espere aqui, pediu ela. Eu volto logo.\n\n- Anote tudo no caderno. Depois me avise, disse ele."
        found = [i for i in compare(original, candidate)["issues"] if i["code"] == "sentence_dropped"]
        self.assertEqual([i["sentence"] for i in found], ["- Conte as caixas da sala."])

    def test_control_dialogue_punctuation_only_is_not_a_drop(self):
        original = ("- Espere aqui, pediu ela. Eu volto logo.\n\n- Conte as caixas da sala. Anote tudo no caderno. "
                    "Depois me avise, disse ele.")
        candidate = original.replace("- ", "— ").replace(", pediu ela.", " — pediu ela.")
        self.assertNotIn("sentence_dropped", codes(original, candidate))

    def test_control_the_sentence_moved_is_not_dropped(self):
        moved = ("Leia com calma. O técnico chegou cedo e abriu o quadro de luz do prédio. "
                 "Depois ele trocou o disjuntor queimado e testou as tomadas.")
        self.assertNotIn("sentence_dropped", codes(TEXT, moved))

    def test_control_a_paraphrase_of_the_neighbours_is_not_reported(self):
        candidate = ("Cedo, o técnico chegou e abriu o quadro de luz do prédio. "
                     "Em seguida trocou o disjuntor queimado e testou as tomadas.")
        self.assertNotIn("sentence_dropped", codes(TEXT, candidate))

    def test_control_two_word_sentences_stay_below_the_structural_floor(self):
        original = "Ele abriu a porta da sala. Entre já. Ela entrou e sentou perto da janela."
        self.assertNotIn("sentence_dropped", codes(original, original.replace("Entre já. ", "")))


if __name__ == "__main__":
    unittest.main()
