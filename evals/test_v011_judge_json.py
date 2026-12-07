"""v0.11 (A-28): a judge answer was cut out with a greedy ``{.*}``, from the first "{" to the last "}".

Found when the rewording controls crashed on a real Haiku answer ("Extra data"): an object followed by a
remark with braces, or by a second object, became invalid JSON. In the engine that failed closed (the
vote was asked again), but a valid answer was thrown away. One object is read; text after it is
reported as a repair; a second object is an ambiguous answer and is refused, never chosen."""
import sys
import unittest
from pathlib import Path

from voznativa.engine import _extract_json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from v011_judge import one_json_object  # noqa: E402

ONE = '{"verdict": "equivalent", "claims": [{"source": "a", "status": "preserved"}]}'


class EngineJudgeJson(unittest.TestCase):
    def test_a_plain_object(self):
        self.assertEqual(_extract_json(ONE)[0]["verdict"], "equivalent")

    def test_an_object_followed_by_a_remark_with_braces(self):
        data, repairs = _extract_json(ONE + "\n\nObs.: o campo {source} foi copiado do original.")
        self.assertEqual(data["verdict"], "equivalent")
        self.assertTrue(repairs)

    def test_a_fenced_object_with_a_trailing_comma_is_still_repaired(self):
        data, repairs = _extract_json('```json\n{"verdict": "uncertain", "claims": [],}\n```')
        self.assertEqual(data["verdict"], "uncertain")
        self.assertIn("removed trailing commas", repairs)

    def test_two_objects_are_ambiguous(self):
        with self.assertRaisesRegex(ValueError, "more than one"):
            _extract_json('{"verdict": "not_equivalent"}\n{"verdict": "equivalent"}')

    def test_no_object(self):
        with self.assertRaises(ValueError):
            _extract_json("não consegui julgar")


class ScriptJudgeJson(unittest.TestCase):
    def test_one_object_with_a_remark(self):
        self.assertEqual(one_json_object(ONE + " (veja {x})")["verdict"], "equivalent")

    def test_two_objects_are_refused(self):
        self.assertIsNone(one_json_object('{"verdict": "not_equivalent"} {"verdict": "equivalent"}'))

    def test_no_object(self):
        self.assertIsNone(one_json_object("sem resposta"))


if __name__ == "__main__":
    unittest.main()
