"""v0.50: a session the host did not run is not a session without the Skill, and each hurried request says what it asks for."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))


@unittest.skipUnless((ROOT / "scripts" / "experiments" / "v050_trigger.py").exists(), "scripts are not in the wheel")
class TheMeasure(unittest.TestCase):
    def test_a_session_that_did_not_run_is_not_counted_as_one_without_the_skill(self):
        import v050_trigger
        with tempfile.TemporaryDirectory() as folder:
            for k, row in enumerate(({"skill_invoked": True}, {"skill_invoked": False}, {"skill_invoked": False, "not_run": "quota"})):
                Path(folder, f"dev-for-00-{k}__new.json").write_text(json.dumps(row), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                total = v050_trigger.show("dev", ["new"], Path(folder))
        self.assertEqual({k: total["new"]["for"][k] for k in ("sessions", "used", "not_run")}, {"sessions": 2, "used": 1, "not_run": 1})

    def test_the_requests_of_the_conference_were_not_used_to_choose_the_description(self):
        import v050_trigger
        groups = {name: set(v["for"]) | set(v["others"]) for name, v in v050_trigger.SETS.items()}
        self.assertFalse(groups["dev"] & groups["conf"])
        for which, kinds in v050_trigger.KIND.items():
            self.assertEqual(len(kinds), len(v050_trigger.SETS[which]["for"]))


if __name__ == "__main__":
    unittest.main()
