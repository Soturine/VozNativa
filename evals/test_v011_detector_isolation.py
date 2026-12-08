"""Q09 (v0.11 frozen criterion): the AI-detector measurement is isolated from generation and acceptance.

The detector adapters live in ``evals/external_detection`` and are driven only by ``scripts/detector_bench.py``.
No product module may import them, and running a rewrite or a comparison must not load them: a detector score
never shapes a rewrite and never accepts a candidate. Checked two ways: statically (no product source mentions
the package) and dynamically (a fresh interpreter runs ``compare`` and a static-provider ``rewrite`` and then
lists the loaded modules)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DETECTOR_NAMES = ("external_detection", "detector_bench")

PROBE = r"""
import json, sys
from voznativa.compare import compare
from voznativa.engine import rewrite
from voznativa.providers import StaticProvider
from voznativa.router import route
text = "O relatório sai na sexta-feira, segundo a diretora."
compare(text, "O relatório sai na sexta, segundo a diretora.")
rewrite(text, route(text), StaticProvider("O relatório sai na sexta, segundo a diretora."), force=True, attempts=1)
print(json.dumps(sorted(sys.modules)))
"""


class DetectorIsolation(unittest.TestCase):
    def test_no_product_module_refers_to_the_detectors(self):
        offenders = [str(p.relative_to(ROOT)) for p in (ROOT / "voznativa").rglob("*.py")
                     if any(name in p.read_text(encoding="utf-8") for name in DETECTOR_NAMES)]
        self.assertEqual(offenders, [])

    def test_rewrite_and_compare_do_not_load_the_detectors(self):
        done = subprocess.run([sys.executable, "-c", PROBE], cwd=ROOT, capture_output=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace")[-800:])
        loaded = json.loads(done.stdout.decode("utf-8").strip().splitlines()[-1])
        self.assertEqual([m for m in loaded if any(name in m for name in DETECTOR_NAMES)], [])
        self.assertIn("voznativa.engine", loaded)


if __name__ == "__main__":
    unittest.main()
