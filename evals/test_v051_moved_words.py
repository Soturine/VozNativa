"""v0.51: in a requested cut, a "não", a "pode" or a "devido a" that left with its clause is a question; one gone from what stayed is a failure.
And words that look alike and mean different things are pointed out."""
import sys
import unittest
from pathlib import Path

from voznativa.compare import compare
from voznativa.plain import page

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "scripts" / "experiments")]

NEWS = ("A biblioteca do bairro Pedreira fechou na terça-feira devido a um vazamento no telhado, e os leitores não podem renovar empréstimos pelo balcão. "
        "Segundo a diretora, a previsão é que o prédio reabra em abril. O acervo de mapas antigos pode sofrer danos com a umidade. "
        "A coleção infantil foi levada para a escola vizinha, onde as crianças continuam com as rodas de leitura.")


def about(report, *categories):
    return [(i["code"], i["severity"]) for i in report["issues"] if i["severity"] == "critical" and i["code"].split("_")[0] in categories]


class WordsThatWentWithTheirClause(unittest.TestCase):
    def test_what_was_left_out_takes_its_words_along(self):
        for short in ("A biblioteca do bairro Pedreira fechou na terça-feira.",
                      "A biblioteca do bairro Pedreira fechou na terça-feira e deve reabrir em abril.",
                      "A coleção infantil da biblioteca foi levada para a escola vizinha."):
            with self.subTest(short):
                self.assertEqual(about(compare(NEWS, short, omission_allowed=True), "negation", "modality", "causality"), [])

    def test_a_word_gone_from_what_stayed_and_reworded_is_for_whoever_reads(self):  # v0.80: up to v0.79, a failure
        for short in ("A biblioteca fechou na terça-feira. O acervo de mapas antigos sofre danos com a umidade.",
                      "A biblioteca fechou na terça-feira. O acervo de mapas antigos deve sofrer danos com a umidade."):
            with self.subTest(short):
                asked = [i for i in compare(NEWS, short, omission_allowed=True)["issues"] if i.get("rewording") == "reader_decides"]
                self.assertTrue(asked and all(i["severity"] == "major" and i["counted"] for i in asked))

    def test_a_word_gone_from_what_stayed_is_still_a_failure(self):
        for short in ("A biblioteca do bairro Pedreira fechou na terça-feira, e os leitores podem renovar empréstimos pelo balcão.",
                      "A biblioteca do bairro Pedreira fechou na terça-feira apesar de um vazamento no telhado."):
            with self.subTest(short):
                self.assertNotEqual(about(compare(NEWS, short, omission_allowed=True), "negation", "modality", "causality"), [])

    def test_a_word_put_on_what_the_source_says_without_it_is_a_failure(self):
        # one "talvez" in and one "pode" out leave a smaller count, which neither version calls a failure: here the source has none
        source = NEWS.replace(" pode sofrer", " sofreu").replace("não podem renovar", "não renovam")
        for short in ("A biblioteca do bairro Pedreira não fechou na terça-feira, e os leitores não renovam empréstimos.",
                      "A biblioteca do bairro Pedreira talvez fechou na terça-feira."):
            with self.subTest(short):
                self.assertEqual(compare(source, short, omission_allowed=True)["status"], "fail")

    def test_without_a_request_nothing_changes(self):
        short = "A biblioteca do bairro Pedreira fechou na terça-feira."
        self.assertFalse([i for i in compare(NEWS, short)["issues"] if i.get("rewording") == "word_followed_its_clause"])


class WordsThatLookAlike(unittest.TestCase):
    PAIRS = (("A reforma vai de encontro ao que os moradores pediram.", "A reforma vai ao encontro do que os moradores pediram."),
             ("A comissão ratificou o edital na sexta-feira.", "A comissão retificou o edital na sexta-feira."),
             ("O risco de desabamento é iminente.", "O risco de desabamento é eminente."),
             ("O mandato da síndica termina em junho.", "O mandado da síndica termina em junho."))

    def test_the_swap_is_pointed_out_both_ways(self):
        for one, other in self.PAIRS:
            for before, after in ((one, other), (other, one)):
                with self.subTest(after):
                    self.assertIn("lookalike_swapped", [i["code"] for i in compare(before, after)["issues"] if i["severity"] == "major"])

    def test_another_word_or_the_same_one_is_not(self):
        for before, after in (("A comissão ratificou o edital.", "A comissão confirmou o edital."), ("O pedido foi diferente do usual.", "O pedido foi deferido."),
                              ("A síndica ratificou o edital e retificou a ata.", "A síndica retificou a ata e ratificou o edital.")):
            with self.subTest(after):
                self.assertNotIn("lookalike_swapped", [i["code"] for i in compare(before, after)["issues"]])

    def test_the_plain_page_says_which(self):
        said = page(compare(*self.PAIRS[1]))
        self.assertIn('"ratificou" virou "retificou"', said)
        self.assertTrue(said.startswith("CONFERIR"))


class TheMeasure(unittest.TestCase):
    def test_an_alteration_only_the_old_version_sees_is_an_escape(self):
        import contextlib
        import io
        import json
        import tempfile
        import v051_moved_words
        row = {"id": "t", "status": "review_required", "failures": [], "questions": []}
        with tempfile.TemporaryDirectory() as folder:
            files = []
            for name, failures in (("old", ["negation_changed:negation"]), ("new", [])):
                files.append(Path(folder, name))
                files[-1].write_text(json.dumps({"rows": [{**row, "altered": [["not_out", {"status": "fail" if failures else "review_required", "failures": failures}]]}]}),
                                     encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                total = v051_moved_words.count(*files)
        self.assertEqual((total["caught_old"], len(total["escaped"])), (1, 1))


if __name__ == "__main__":
    unittest.main()
