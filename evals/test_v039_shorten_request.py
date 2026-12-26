"""v0.39 (C8, live session): the engine treats a requested cut as a question; the ``compare`` an agent runs had no way to know of the
request, so every good summary failed and the agent gave up shortening."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LONG = ("O curso de cerâmica começa em 4 de maio e termina em 29 de junho, sempre às terças. A turma tem 14 vagas. "
        "A matrícula não será devolvida em caso de desistência. O forno novo custou R$ 7.300,00 e chega em abril.")
SHORT = "O curso de cerâmica começa em 4 de maio, às terças. A matrícula não será devolvida em caso de desistência."
CHANGED = "O curso de cerâmica começa em 5 de maio, às terças. A matrícula não será devolvida em caso de desistência."
FLIPPED = "O curso de cerâmica começa em 4 de maio, às terças. A matrícula será devolvida em caso de desistência."
ASK = ("--shorten-request", "Resuma em duas frases.")


def run(command, candidate, *flags):
    with tempfile.TemporaryDirectory() as tmp:
        a, b = Path(tmp) / "a.txt", Path(tmp) / "b.txt"
        a.write_text(LONG, encoding="utf-8")
        b.write_text(candidate, encoding="utf-8")
        done = subprocess.run([sys.executable, "-m", "voznativa", command, str(a), str(b), *flags], capture_output=True)
    out = done.stdout.decode("utf-8")
    return done.returncode, json.loads(out) if command == "compare" else out


class ShortenRequest(unittest.TestCase):
    def test_a_requested_cut_is_a_question_and_the_report_lists_what_is_gone(self):
        self.assertEqual(run("compare", SHORT)[0], 1)
        code, report = run("compare", SHORT, *ASK)
        self.assertEqual((code, report["status"], report["safe_to_auto_accept"]), (2, "review_required", False))
        left = report["requested_omission"]
        self.assertEqual(left["request"], ASK[1])
        self.assertLessEqual({"29 de junho", "14", "R$ 7.300,00"}, set(left["left_out"]))

    def test_the_request_never_covers_a_change(self):
        for candidate in (CHANGED, FLIPPED):
            with self.subTest(candidate):
                self.assertEqual(run("compare", candidate, *ASK)[0], 1)

    def test_a_text_that_is_not_shorter_gets_no_allowance(self):
        longer = SHORT + " " + "A professora recebe todos na porta e mostra a sala, o torno, as tintas e o jardim dos fundos." * 2
        self.assertEqual(run("compare", longer, *ASK)[0], 1)

    def test_the_judge_reads_the_request(self):
        self.assertIn(ASK[1], run("judge-prompt", SHORT, *ASK)[1])
        self.assertNotIn(ASK[1], run("judge-prompt", SHORT)[1])

    def test_an_empty_request_is_refused(self):
        self.assertEqual(run("judge-prompt", SHORT, "--shorten-request", " ")[0], 64)


if __name__ == "__main__":
    unittest.main()
