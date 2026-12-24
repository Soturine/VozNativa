"""v0.24 F1: a run of units removed between neighbours kept word for word is reported whatever its length, and at the
start or the end of the text, where there is only one neighbour. Before, a list of short items longer than three (the
caption of ``s10-0023``) and a short first or last sentence went away without a word."""
import unittest

from voznativa.compare import compare

HEAD = "O museu abriu a sala dos relógios em maio. A visita dura cerca de uma hora."
TAIL = "O catálogo está na recepção. As fotografias são do acervo da casa."


def dropped(source, candidate):
    return [i["sentence"] for i in compare(source, candidate)["issues"] if i["code"] == "sentence_dropped"]


class DroppedRuns(unittest.TestCase):
    def test_a_long_run_of_short_items(self):
        items = "A. Mola. B. Pino de aço. C. Roda. D. Tampa de vidro. E. Corda fina."
        self.assertTrue(dropped(f"{HEAD} {items} {TAIL}", f"{HEAD} {TAIL}"))

    def test_a_long_run_of_short_replies(self):
        replies = "Eu não vi. Nem ela viu. Quem foi então? Foi o vento. Só pode ser."
        self.assertTrue(dropped(f"{HEAD} {replies} {TAIL}", f"{HEAD} {TAIL}"))

    def test_a_short_last_sentence(self):
        self.assertEqual(dropped(f"{HEAD} {TAIL} O que há a esconder?", f"{HEAD} {TAIL}"), ["O que há a esconder?"])

    def test_a_short_first_sentence(self):
        self.assertEqual(dropped(f"Basta que seja bonita. {HEAD} {TAIL}", f"{HEAD} {TAIL}"), ["Basta que seja bonita."])


class NothingDropped(unittest.TestCase):
    def test_a_short_sentence_joined_to_its_neighbour(self):
        source = f"{HEAD} Ninguém sabe a hora. {TAIL}"
        candidate = f"{HEAD} Ninguém sabe a hora; o{TAIL[1:]}"
        self.assertEqual(dropped(source, candidate), [])

    def test_a_short_last_sentence_moved_to_the_start(self):
        self.assertEqual(dropped(f"{HEAD} {TAIL} Volte sempre que quiser.",
                                 f"Volte sempre que quiser. {HEAD} {TAIL}"), [])

    def test_a_short_last_sentence_rewritten(self):
        self.assertEqual(dropped(f"{HEAD} {TAIL} Volte sempre que quiser.", f"{HEAD} {TAIL} Volte quando quiser."), [])

    def test_the_same_text(self):
        self.assertEqual(dropped(f"{HEAD} {TAIL}", f"{HEAD} {TAIL}"), [])


if __name__ == "__main__":
    unittest.main()
