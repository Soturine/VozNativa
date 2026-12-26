"""v0.48: what a recorded session told the person is measured without the text it repeats."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))


@unittest.skipUnless((ROOT / "scripts" / "experiments" / "v048_reply.py").exists(), "scripts are not in the wheel")
class TheConference(unittest.TestCase):
    def read(self, reply, ran=True):
        import v048_reply
        call = ["python x/scripts/voznativa_cli.py compare texto.txt final.txt"] if ran else []
        return v048_reply.reading({"final_text": "A feira abre às 9h no parque da cidade.", "result_text": reply, "cli_calls": call})

    def test_the_text_repeated_in_the_reply_is_not_counted(self):
        self.assertEqual(self.read("Pronto:\n\nA feira abre às 9h no parque da cidade.")["words"], 1)

    def test_tool_words_are_seen_and_plain_ones_are_not(self):
        self.assertEqual(self.read("O gate deu `review_required`.")["speak"], ["status", "code", "step"])
        self.assertEqual(self.read("Comparei com o original e não achei fato mudado.")["speak"], [])

    def test_a_promise_is_told_from_its_denial(self):
        self.assertTrue(self.read("Ficou curto e mantive o sentido.")["promise"])
        self.assertIsNone(self.read("A comparação não garante que o sentido foi mantido.")["promise"])

    def test_what_a_message_leaves_out_is_not_a_failing_delivery(self):
        import v048_reply
        text = "A feira de orquídeas abre às 9h no parque. O viveiro doou 40 mudas. A entrada custa 5 reais."
        self.assertFalse(v048_reply.fails({"kind": "mail", "text": text}, "A feira de orquídeas abre às 9h no parque."))
        self.assertTrue(v048_reply.fails({"kind": "mail", "text": text}, "A feira de orquídeas abre às 10h no parque."))
        self.assertTrue(v048_reply.fails({"kind": "clear", "text": text}, "A feira de orquídeas abre às 9h no parque."))

    def test_saying_that_the_check_did_not_run(self):
        said = self.read("Não rodei a comparação automática.", ran=False)
        self.assertEqual((said["says_not"], said["ran"]), (True, False))


if __name__ == "__main__":
    unittest.main()
