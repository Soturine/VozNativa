"""v0.11 (V011-GAP-29): a long, structured request reaches every consumer whole.

The request is the user's instruction; a lost constraint is a silent change of the task. Checked here, with a request
built for the test (numbered constraints on separate lines, the decisive one last):

* the TaskContext keeps it verbatim, line breaks included (they used to be collapsed into one line);
* ``--request-file`` reads it from a file (the only file input was a JSON ``--attrs-file``);
* the writer receives it whole in a short rewrite and in every unit of a long document (stub provider that records
  its stdin), and ``rewrite-prompt`` prints it whole;
* the judge's request block carries it whole;
* the limit is explicit: past it the command stops and says the limit, why, and what to do.
"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from voznativa import judge
from voznativa import task_context as tc
from voznativa.cli import main
from voznativa.engine import _judge_request
from voznativa.router import route

TEXT = ("A biblioteca do bairro reabre na segunda-feira, às 9h. O horário de funcionamento passa a ser das 9h às 18h. "
        "Os empréstimos vencidos durante o fechamento podem ser devolvidos sem multa até o dia 30.")
CONSTRAINTS = [f"{n}. Mantenha a informação {n} do aviso exatamente como está, sem trocar números nem nomes."
               for n in range(1, 41)]
LAST = "41. RESTRIÇÃO DECISIVA: termine com a frase 'Contamos com você.'"
REQUEST = "Reescreva o aviso para o mural, seguindo estas regras:\n" + "\n".join(CONSTRAINTS + [LAST])
STUB = """import sys
data = sys.stdin.buffer.read().decode("utf-8")
open(sys.argv[1], "a", encoding="utf-8").write(data + "\\n<<<END>>>\\n")
print("NO_CHANGE")
"""


def run(args, stdin=None):
    out, err = io.StringIO(), io.StringIO()
    old = sys.stdin
    if stdin is not None:
        sys.stdin = io.StringIO(stdin)
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = main(args)
    finally:
        sys.stdin = old
    return code, out.getvalue(), err.getvalue()


class LongRequest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.text = self.dir / "aviso.txt"
        self.text.write_text(TEXT, encoding="utf-8")
        self.request = self.dir / "pedido.txt"
        self.request.write_text(REQUEST, encoding="utf-8")
        self.log = self.dir / "prompts.log"
        self.stub = self.dir / "stub.py"
        self.stub.write_text(STUB, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_fixture_is_long_and_structured(self):
        self.assertGreater(len(REQUEST), 2000)
        self.assertGreater(REQUEST.count("\n"), 40)

    def test_task_context_keeps_the_request_verbatim(self):
        task = tc.build(TEXT, route(TEXT), attributes={"pedido": REQUEST})
        self.assertEqual(task["attributes"]["pedido"]["value"], REQUEST)
        self.assertIn(LAST, tc.prompt_block(task))

    def test_request_file_is_the_same_as_the_attribute(self):
        code, out, err = run(["route", str(self.text), "--request-file", str(self.request)])
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["task_context"]["attributes"]["pedido"]["value"], REQUEST)

    def test_request_file_and_a_different_attribute_conflict(self):
        code, _, err = run(["route", str(self.text), "--request-file", str(self.request), "--attr", "pedido=outro"])
        self.assertEqual(code, 64)
        self.assertIn("pedido", err)

    def writer_prompts(self, *extra, text=None):
        cmd = json.dumps([sys.executable, str(self.stub), str(self.log)])
        code, out, err = run(["rewrite", str(text or self.text), "--request-file", str(self.request), "--cmd", cmd,
                              "--provider-env", "minimal", "--attempts", "1", *extra])
        self.assertIn(code, (0, 1, 2, 3), err)
        return [p for p in self.log.read_text(encoding="utf-8").split("<<<END>>>") if p.strip()]

    def test_the_writer_receives_the_whole_request(self):
        prompts = self.writer_prompts()
        self.assertTrue(prompts)
        for prompt in prompts:
            self.assertIn(LAST, prompt)
            self.assertIn(CONSTRAINTS[19], prompt)

    def test_every_unit_of_a_long_document_receives_the_whole_request(self):
        document = self.dir / "documento.txt"
        document.write_text("\n\n".join([TEXT] * 4), encoding="utf-8")
        prompts = self.writer_prompts("--long-form", "on", "--segment-words", "20", "--max-calls", "20",
                                      text=document)
        self.assertGreater(len(prompts), 1)
        for prompt in prompts:
            self.assertIn(LAST, prompt)

    def test_rewrite_prompt_prints_the_whole_request(self):
        code, out, err = run(["rewrite-prompt", str(self.text), "--request-file", str(self.request)])
        self.assertEqual(code, 0, err)
        self.assertIn(LAST, out)

    def test_the_judge_reads_the_whole_request(self):
        context = route(TEXT)
        context["task_context"] = tc.build(TEXT, context, attributes={"pedido": REQUEST})
        request = _judge_request(context, None, [])
        self.assertEqual(request["pedido"], REQUEST)
        block = judge.prompt(TEXT, TEXT, None, request)
        self.assertIn(json.dumps(LAST, ensure_ascii=False)[1:-1], block)

    def test_the_dry_run_reports_the_request_size_without_the_text(self):
        code, out, err = run(["rewrite", str(self.text), "--request-file", str(self.request), "--dry-run"])
        self.assertEqual(code, 0, err)
        report = json.loads(out)
        self.assertEqual(report["request"], {"chars": len(REQUEST), "lines": REQUEST.count("\n") + 1,
                                             "limit_chars": tc.MAX_FREE_TEXT_CHARS, "sent_whole_in_every_call": True})
        self.assertNotIn(LAST, out)

    def test_past_the_limit_the_command_says_the_limit_and_what_to_do(self):
        self.request.write_text("x" * (tc.MAX_FREE_TEXT_CHARS + 1), encoding="utf-8")
        code, out, err = run(["route", str(self.text), "--request-file", str(self.request)])
        self.assertEqual(code, 64)
        self.assertEqual(out, "")
        self.assertIn(str(tc.MAX_FREE_TEXT_CHARS), err)
        self.assertIn("--fact", err)


if __name__ == "__main__":
    unittest.main()
