"""v0.11 CP13 (V08-GAP-23, promised in 0.10): ``--provider-env minimal`` is the default.

The model process gets only what a CLI needs to start (MINIMAL_ENV) plus the
names the user allows. ``inherit`` stays available explicitly, and still warns
about credential-like variables."""
import json
import os
import sys
import unittest
from unittest import mock

from voznativa.config import KEYS
from voznativa.providers import CommandProvider, inherited_credential_warnings

PY = sys.executable
DUMP_ENV = "import json, os; print(json.dumps(sorted(os.environ)))"


class MinimalByDefault(unittest.TestCase):
    def test_provider_default_is_minimal(self):
        self.assertEqual(CommandProvider([PY, "-c", "print(1)"]).env, "minimal")

    def test_config_default_is_minimal(self):
        self.assertEqual(KEYS["provider_env"][1], "minimal")

    def test_unrelated_secret_does_not_reach_the_model_process(self):
        with mock.patch.dict(os.environ, {"VOZNATIVA_FAKE_SECRET_TOKEN": "x"}, clear=False):
            names = json.loads(CommandProvider([PY, "-c", DUMP_ENV]).generate("x")[0])
        self.assertNotIn("VOZNATIVA_FAKE_SECRET_TOKEN", [n.upper() for n in names])

    def test_encoding_settings_reach_the_model_process(self):
        # qualify (and many Windows shells) run with PYTHONUTF8=1, so the engine decodes the model's
        # output as UTF-8; a Python model process without it printed cp1252 and "é" came back as U+FFFD
        enc = {"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
        with mock.patch.dict(os.environ, enc, clear=False):
            out = CommandProvider([PY, "-c", "import sys; print(sys.stdout.encoding)"]).generate("x")[0]
        self.assertEqual(out.strip().lower().replace("-", ""), "utf8")

    def test_allow_list_still_passes_a_named_variable(self):
        with mock.patch.dict(os.environ, {"VOZNATIVA_FAKE_SECRET_TOKEN": "x"}, clear=False):
            names = json.loads(CommandProvider([PY, "-c", DUMP_ENV],
                                               env_allow=("VOZNATIVA_FAKE_SECRET_TOKEN",)).generate("x")[0])
        self.assertIn("VOZNATIVA_FAKE_SECRET_TOKEN", [n.upper() for n in names])

    def test_inherit_is_explicit_and_still_warns(self):
        with mock.patch.dict(os.environ, {"DEMO_SECRET": "v"}, clear=False):
            inherit = CommandProvider([PY, "-c", "print(1)"], env="inherit")
            names = json.loads(CommandProvider([PY, "-c", DUMP_ENV], env="inherit").generate("x")[0])
        self.assertTrue(any("credential-like" in w for w in inherit.warnings))
        self.assertIn("DEMO_SECRET", [n.upper() for n in names])
        self.assertNotIn("0.11", " ".join(inherited_credential_warnings("inherit", {"A_TOKEN": "1"})))

    def test_default_provider_has_no_credential_warning(self):
        with mock.patch.dict(os.environ, {"DEMO_SECRET": "v"}, clear=False):
            self.assertFalse(any("credential-like" in w for w in CommandProvider([PY, "-c", "print(1)"]).warnings))


if __name__ == "__main__":
    unittest.main()
