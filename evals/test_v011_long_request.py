"""v0.11 (V011-GAP-25): the user's request is free text with its own length limit, and an explicit request
that cannot be admitted stops the command instead of disappearing.

Found in the v011m rerun: a 348-character ``pedido`` was refused by the 200-character limit meant for short
attribute values, the refusal went only to ``task_context.rejected``, and the dry run still reported
``would_call_model: true``: the writer and the judge ran as if there were no request.
"""
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from voznativa import task_context as tc
from voznativa.cli import main
from voznativa.router import route

TEXT = "Senhores pais, a excursão ao planetário sai às 7h. Tragam lanche e garrafa de água."
# Built for the test: a plausible request longer than 200 characters, with commas.
LONG_REQUEST = ("Reescreva como uma mensagem curta para o grupo dos pais, em tom cordial mas direto, mantendo o "
                "horário e o que precisam levar; não acrescente informação que não esteja no aviso, não use "
                "emojis, e deixe a frase do lanche por último, porque é o que mais esquecem de mandar.")


class LongRequest(unittest.TestCase):
    def test_fixture_is_over_the_short_value_limit(self):
        self.assertGreater(len(LONG_REQUEST), tc.MAX_VALUE_CHARS)

    def test_a_long_request_is_kept_whole(self):
        task = tc.build(TEXT, route(TEXT), attributes={"pedido": LONG_REQUEST})
        self.assertEqual(task["rejected"], [])
        self.assertEqual(task["attributes"]["pedido"]["value"], LONG_REQUEST)

    def test_short_attributes_keep_their_limit(self):
        task = tc.build(TEXT, route(TEXT), attributes={"tom": "a" * (tc.MAX_VALUE_CHARS + 1)})
        self.assertEqual([r["name"] for r in task["rejected"]], ["tom"])

    def test_an_explicit_request_that_cannot_be_admitted_stops(self):
        with self.assertRaises(ValueError) as caught:
            tc.build(TEXT, route(TEXT), attributes={"pedido": "x" * (tc.MAX_FREE_TEXT_CHARS + 1)})
        self.assertIn("pedido", str(caught.exception))

    def test_cli_refuses_instead_of_running_without_the_request(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.txt"
            path.write_text(TEXT, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["route", str(path), "--attr", "pedido=" + "x" * (tc.MAX_FREE_TEXT_CHARS + 1)])
        self.assertEqual(code, 64)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("pedido", err.getvalue())

    def test_cli_carries_a_long_request(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.txt"
            path.write_text(TEXT, encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                code = main(["route", str(path), "--attr", "pedido=" + LONG_REQUEST])
        self.assertEqual(code, 0)
        self.assertIn(LONG_REQUEST, out.getvalue())


if __name__ == "__main__":
    unittest.main()
