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
PAGE = {name: (SITE / name).read_text(encoding="utf-8") for name in ("index.html", "en/index.html", "style.css", "app.js", "textos.js", "demo.js")}
HTML = ("index.html", "en/index.html")
WORDS = dict(zip(("pt", "en"), PAGE["textos.js"].split("\n  pt: {", 1)[1].split("\n  en: {", 1)))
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
        for language, text in WORDS.items():
            spoken = set(re.findall(r"(\w+): \"", text.split("ditos: {", 1)[1].split("},", 1)[0]))
            for key, answer in answers.items():
                for issue in answer["issues"]:
                    self.assertTrue({issue.get("type"), issue["code"]} & spoken, (language, key, issue))

    def test_the_examples_of_the_functions_have_the_answer_the_page_gives(self):
        shown = json.loads(PAGE["demo.js"].split("=", 1)[1].strip().rstrip(";"))["functions"]
        self.assertEqual(["review_required", "fail"], shown["summary"]["answers"])
        self.assertEqual("fail", shown["science"]["status"])
        self.assertEqual(["Fazem"], [f["text"] for f in shown["diagnosis"]["found"]])          # and not "tem muita gente"
        self.assertEqual("fail", shown["quotation"]["status"])
        self.assertEqual("no_change", shown["literature"]["decision"])


class TheTwoLanguages(unittest.TestCase):
    def test_both_say_the_same_things(self):
        keys = [re.findall(r"^\s+(\w+): |, (\w+): (?=[\"\[{nv])", text, re.M) for text in WORDS.values()]
        self.assertEqual(*keys)
        ids = [re.findall(r'\bid="([^"]+)"', PAGE[name]) for name in HTML]
        self.assertEqual(*ids)
        tags = [re.findall(r"<(\w+)", PAGE[name]) for name in HTML]
        self.assertEqual(*tags)

    def test_each_page_points_to_the_other_and_to_itself(self):
        for name, language, own, other in (("index.html", "pt-BR", "", 'href="en/"'), ("en/index.html", "en", "en/", 'href="../"')):
            html = PAGE[name]
            self.assertIn(f'<html lang="{language}">', html)
            self.assertIn(f'<link rel="canonical" href="https://soturine.github.io/VozNativa/{own}">', html)
            self.assertIn(other, html)
            for lang in ("pt-BR", "en"):
                self.assertIn(f'hreflang="{lang}"', html)

    def test_no_sentence_of_the_english_page_was_left_in_portuguese(self):
        html = re.sub(r'<(\w+)[^>]*lang="pt-BR"[^>]*>.*?</\1>', "", PAGE["en/index.html"])
        self.assertEqual([], re.findall(r">[^<]*[ãõçáéíóúâêô][^<]*<", html))


class ThePageStandsAlone(unittest.TestCase):
    def test_nothing_is_loaded_from_another_server(self):
        for tag in (t for name in HTML for t in re.findall(r"<(?:script|link|img|iframe|source)\b[^>]*>", PAGE[name])):
            if not re.search(r'rel="(?:canonical|alternate)"', tag):                # an address, and nothing the browser loads
                self.assertNotRegex(tag, r"(?:src|href)=\"(?:https?:)?//")
        self.assertNotRegex(PAGE["style.css"], r"url\(\s*[\"']?(?:https?:)?//|@import")
        self.assertNotRegex(PAGE["app.js"] + PAGE["textos.js"], r"\bfetch\(|XMLHttpRequest|sendBeacon|localStorage|document\.cookie")
        for name in HTML:
            self.assertIn("default-src 'none'", PAGE[name])

    def test_every_local_file_and_anchor_exists(self):
        for html, folder in ((PAGE[name], (SITE / name).parent) for name in HTML):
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
                    file = folder / ref
                    self.assertTrue((file / "index.html" if file.is_dir() else file).is_file(), ref)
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
