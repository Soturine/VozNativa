"""The public page says only what the engine answers, and asks nothing of any other server.

``site/demo.js`` holds real outputs written by ``scripts/build_site_demo.py``; the page is static and is published alone,
without the documentation folder.
"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGE = {name: (SITE / name).read_text(encoding="utf-8") for name in ("index.html", "style.css", "app.js", "demo.js")}
REPO = "https://github.com/Soturine/VozNativa"


class TheDemonstrationsAreReal(unittest.TestCase):
    def test_demo_js_is_what_the_engine_answers_today(self):
        run = subprocess.run([sys.executable, "-X", "utf8", "scripts/build_site_demo.py", "--check"], cwd=ROOT,
                             capture_output=True, encoding="utf-8")
        self.assertEqual(0, run.returncode, run.stdout + run.stderr)

    def test_what_the_page_says_about_each_answer_holds(self):
        demo = json.loads(PAGE["demo.js"].split("=", 1)[1].strip().rstrip(";"))
        answers = demo["gate"]["answers"]
        self.assertEqual(2 ** len(demo["gate"]["damage"]), len(answers))
        self.assertEqual("no_deterministic_issues", answers["nada"]["status"])
        self.assertEqual("review_required", answers["acao"]["status"])
        self.assertEqual({"fail"}, {a["status"] for key, a in answers.items() if key not in ("nada", "acao")})
        spoken = set(re.findall(r"^\s{4}(\w+): \"|, (\w+): \"[AO] ", PAGE["app.js"], re.M))
        spoken = {name for pair in spoken for name in pair if name}
        for key, answer in answers.items():
            for issue in answer["issues"]:
                self.assertTrue({issue.get("type"), issue["code"]} & spoken, (key, issue))


class ThePageStandsAlone(unittest.TestCase):
    def test_nothing_is_loaded_from_another_server(self):
        html = PAGE["index.html"]
        for tag in re.findall(r"<(?:script|link|img|iframe|source)\b[^>]*>", html):
            self.assertNotRegex(tag, r"(?:src|href)=\"(?:https?:)?//")
        self.assertNotRegex(PAGE["style.css"], r"url\(\s*[\"']?(?:https?:)?//|@import")
        self.assertNotRegex(PAGE["app.js"], r"\bfetch\(|XMLHttpRequest|sendBeacon|localStorage|document\.cookie")
        self.assertIn("default-src 'none'", html)

    def test_every_local_file_and_anchor_exists(self):
        html = PAGE["index.html"]
        ids = set(re.findall(r'\bid="([^"]+)"', html))
        for ref in re.findall(r'(?:src|href)="([^"]+)"', html):
            if ref.startswith("#"):
                self.assertIn(ref[1:], ids)
            elif ref.startswith(REPO + "/blob/main/") or ref.startswith(REPO + "/tree/main/"):
                path = ref.split("/main/", 1)[1]
                if path.startswith("voznativa/") and not (ROOT / "voznativa").is_dir():
                    continue                             # the suite runs against an installed wheel: no source package
                self.assertTrue((ROOT / path).exists(), ref)
            elif not ref.startswith("https://"):
                self.assertTrue((SITE / ref).is_file(), ref)
        for ref in re.findall(r"url\(([^)]+)\)", PAGE["style.css"]):
            self.assertTrue((SITE / ref).is_file(), ref)
        self.assertTrue((SITE / "capa.png").is_file())
        self.assertTrue((SITE / "fonts" / "OFL.txt").is_file())

    def test_no_personal_path_and_motion_can_be_turned_off(self):
        for name, text in PAGE.items():
            self.assertNotRegex(text, r"(?i)[a-z]:[\\/]+users|/home/\w|appdata", name)
        self.assertIn("prefers-reduced-motion:reduce", PAGE["style.css"])
        self.assertIn("prefers-reduced-motion: reduce", PAGE["app.js"])


if __name__ == "__main__":
    unittest.main()
