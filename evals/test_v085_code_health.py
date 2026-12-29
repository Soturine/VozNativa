"""v0.85: the code behind the rules. No name without a definition, no file that never ends, no command that loads what it does not use."""
from __future__ import annotations

import builtins
import dis
import importlib
import os
import pkgutil
import re
import subprocess
import sys
import time
import types
import unittest
from pathlib import Path

import voznativa

ROOT = Path(__file__).resolve().parent.parent
PARAGRAPH = "A reunião foi adiada para 12 de maio porque o prédio não tem energia. O técnico volta na terça.\n\n"


def _codes(code: types.CodeType):
    yield code
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            yield from _codes(const)


class EveryNameIsDefined(unittest.TestCase):
    def test_no_function_reads_a_global_that_does_not_exist(self):
        """A rule that no test text sets off can keep a wrong name for months: Python only complains when the line runs."""
        lost = []
        for info in pkgutil.walk_packages(voznativa.__path__, "voznativa."):
            if info.name.endswith("__main__"):
                continue
            module = importlib.import_module(info.name)
            source = Path(module.__file__)
            code = compile(source.read_text(encoding="utf-8"), str(source), "exec")
            for c in _codes(code):
                for step in dis.get_instructions(c):
                    if step.opname == "LOAD_GLOBAL" and not hasattr(module, step.argval) and not hasattr(builtins, step.argval):
                        lost.append(f"{info.name}.{c.co_name}: {step.argval}")
        self.assertEqual(sorted(set(lost)), [])


class LongRunsEnd(unittest.TestCase):
    """Thirty thousand blank lines, spaces or letters in a row used to take minutes."""

    def _seconds(self, text: str) -> float:
        from voznativa.diagnose import diagnose
        from voznativa.planner import plan
        from voznativa.router import route
        start = time.process_time()
        diagnose(text)
        plan(text, route(text))
        return time.process_time() - start

    def test_blank_lines_spaces_and_letters(self):
        self._seconds(PARAGRAPH)                                    # what is loaded once
        for name, run in (("blank lines", "\n" * 30000), ("spaces", "Nome" + " " * 30000 + "valor."), ("letters", "a" * 30000)):
            with self.subTest(name):
                self.assertLess(self._seconds(PARAGRAPH + run + "\n\n" + PARAGRAPH), 20)

    def test_a_number_of_five_thousand_figures(self):
        from voznativa.compare import compare
        report = compare("O total é " + "7" * 5000 + " reais.", "O total é 5 reais.")
        self.assertTrue(any(i["severity"] == "critical" for i in report["issues"]))

    def test_the_command_after_blank_lines_is_still_protected(self):
        from voznativa.spans import extract
        found = [s for s in extract("Rode:\n\n\n   $ pip install x\n") if s.type == "command"]
        self.assertEqual([s.text for s in found], ["$ pip install x"])


class LettersThatMatchWithoutCase(unittest.TestCase):
    """One Greek letter in the text sent every name to a scan of the whole text."""

    def test_the_letters_python_matches_have_one_key(self):
        from voznativa.text import _NO_KEY, _letters_key
        sample = "ıiIİſsSµμΜβϐΒσςΣθϑΘκϰΚφϕΦπϖΠρϱΡεϵΕkK\u212aåÅ\u212bωΩ\u2126ẛṠṡﬅﬆ"
        for a in sample:
            for b in sample:
                same = re.fullmatch(re.escape(a), b, re.IGNORECASE) is not None
                self.assertEqual(same, _letters_key(a) == _letters_key(b), (a, b))
        self.assertTrue(all(len(_letters_key(chr(c))) == 1 for c in range(0x3000)))
        self.assertNotIn(_NO_KEY, sample)

    def test_the_index_finds_what_the_search_finds(self):
        from voznativa.compare import _whole_word_matches
        from voznativa.text import contains_word
        text = "A Σίσυφος subiu 3 µm; a Ana e a ANA, não a Anabela. O β-caroteno, a ſenhora e a Senhora."
        for name in ("Ana", "ana", "β", "Β", "senhora", "μm", "ΣΊΣΥΦΟΣ", "-caroteno", "Ana e", "a"):
            expected = [m.span() for m in re.finditer(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.IGNORECASE)]
            self.assertEqual(_whole_word_matches(text, name), expected, name)
            self.assertEqual(contains_word(text, name), bool(expected), name)


class EachCommandLoadsWhatItUses(unittest.TestCase):
    def test_compare_does_not_load_the_grammar_rules(self):
        code = ("import sys\nfrom voznativa.compare import compare\n"
                "compare('O prazo é dia 12 de maio. Ana não vai.', 'O prazo é 12 de maio. Ana não vai.')\n"
                "print([m for m in ('diagnose', 'nearwords', 'govern', 'forms') if 'voznativa.' + m in sys.modules])")
        done = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(ROOT)})
        self.assertEqual(done.stdout.strip(), "[]", done.stderr[-400:])


class OneRuleEachFunction(unittest.TestCase):
    def test_the_grammar_rules_are_apart(self):
        """The function that held them all had 286 paths. Each family has its own now, and a new one is one more in the list."""
        from voznativa import diagnose
        rules = diagnose._RULES_BEFORE_CRASE + diagnose._RULES_AFTER_CRASE
        self.assertGreaterEqual(len(rules), 14)
        for rule in rules:
            self.assertTrue(re.search(r"\w", rule.__doc__ or ""), rule.__name__)


if __name__ == "__main__":
    unittest.main()
