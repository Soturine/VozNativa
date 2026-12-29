"""v0.110: the blind review as a page of the site. It never says whose text is whose, and only the click sends anything."""
import base64
import csv
import hashlib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("human_review_package", ROOT / "scripts" / "human_review_package.py")
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)
PAGE = (ROOT / "site/revisao/index.html").read_text(encoding="utf-8")
DATA = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', PAGE, re.S)[1])


def tasks(n=4):
    return {"tasks": [{"task": f"T{i}", "case": f"c{i}", "original": f"[Pedido: Resume.]\n\nTexto {i}",
                       "a": {"arm": "x", "text": f"um {i}"}, "b": {"arm": "y", "text": f"dois {i}"}} for i in range(n)]}


def saved(rows):
    out = io.StringIO()
    csv.writer(out).writerows([["Carimbo de data/hora", "Apelido", "Respostas", "Comentários"], *rows])
    return out.getvalue().encode("utf-8")


class ThePublishedPage(unittest.TestCase):
    def test_it_does_not_say_whose_text_is_whose(self):
        self.assertEqual({"id", "original", "a", "b"}, set().union(*DATA["pairs"]))
        self.assertEqual({"package", "block", "pairs", "questions", "form", "credits"}, set(DATA))
        for w in DATA["credits"].values():
            self.assertEqual({"url", "title", "people", "translators"}, set(w))
        self.assertNotRegex(PAGE, r"(?i)voznativa(?!\.blind_form_answers)|\bskill\b|-blind-\d|\"(?:arm|cand|none|seed)\"")

    def test_it_runs_only_its_own_script_and_sends_only_to_the_form(self):
        csp = re.search(r'Content-Security-Policy" content="([^"]+)"', PAGE)[1]
        script = re.findall(r"<script>(.*?)</script>", PAGE, re.S)
        self.assertEqual(1, len(script))
        digest = base64.b64encode(hashlib.sha256(script[0].encode()).digest()).decode()
        self.assertIn(f"script-src 'sha256-{digest}'", csp)
        self.assertIn("default-src 'none'", csp)
        self.assertTrue(csp.endswith("form-action https://docs.google.com"))
        self.assertNotRegex(PAGE, r"\bfetch\(|XMLHttpRequest|sendBeacon|<link|<img|<iframe|src=")
        self.assertEqual(json.loads((ROOT / "scripts/human_review_form.json").read_text(encoding="utf-8")), DATA["form"])

    def test_it_is_what_the_generator_writes_today(self):
        for name in ("human_review_page.js",):
            self.assertIn((ROOT / "scripts" / name).read_text(encoding="utf-8"), PAGE)
        self.assertEqual(pkg.PLAIN, {q["id"]: q["text"] for q in DATA["questions"]})
        self.assertEqual(hash_of(DATA["pairs"]), DATA["package"])

    def test_every_original_has_its_credit(self):
        self.assertEqual({p["id"] for p in DATA["pairs"]}, set(DATA["credits"]))
        for w in DATA["credits"].values():
            self.assertTrue(w["people"] and w["title"] and w["url"].startswith("https://pt.globalvoices.org/"))
        self.assertIn("CC BY 3.0", PAGE)


class ThePageOfNewRequests(unittest.TestCase):
    page = (ROOT / "site/pedidos/index.html").read_text(encoding="utf-8")

    def test_it_is_what_the_generator_writes_today_and_sends_only_to_the_form(self):
        form = json.loads((ROOT / "scripts/human_review_form.json").read_text(encoding="utf-8"))
        self.assertEqual(pkg.build(tasks(), form)["pedidos-novos.html"], self.page)
        self.assertIn("form-action https://docs.google.com", self.page)
        self.assertIn("form-action 'none'", pkg.build(tasks())["pedidos-novos.html"])
        self.assertNotRegex(self.page, r"(?i)voznativa(?!\.holdout_requests)|\bfetch\(|XMLHttpRequest|<link|<img|src=")

    def test_the_requests_come_back_from_the_form(self):
        first, second = ([{"request": "Revise.", "text": t, "keep": "dia 5"}] for t in ("É dia 5.", 'É "dia 5",\ncerto?'))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "r.csv"
            path.write_bytes(saved([["", "x", "p1 id1 " + json.dumps(first), ""], ["", "x", "p1 id2 [quebrado]", ""], ["", "x", "p1 id1 " + json.dumps(second), ""]]))
            got = pkg.form_requests(path)
            self.assertEqual([second], [f["requests"] for f in got])
            self.assertEqual({"keep": ["dia 5"]}, pkg.holdout(got)["tasks"][0]["checks"])


def hash_of(pairs):
    return pkg.content_hash(json.dumps(pairs, ensure_ascii=False, sort_keys=True))[:16]


class TheAnswersOfTheForm(unittest.TestCase):
    def setUp(self):
        self.tasks = tasks()
        self.package = pkg.form_pairs(self.tasks)[0]
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def read(self, rows, name="r.csv"):
        path = self.folder / name
        path.write_bytes(saved(rows))
        return pkg.form_answers(path, self.tasks)

    def test_marks_and_comments_come_back(self):
        files, other = self.read([["", "Ana", f"v1 {self.package} id1 ana1 ABEN--------", "p01: gostei: muito\np09: não existe"]])
        self.assertEqual(0, other)
        self.assertEqual({"p01": {"meaning": "A", "natural": "B", "send": "equal", "note": "gostei: muito"}, "p02": {"meaning": "neither"}}, files[0]["answers"])
        self.assertEqual(("ana1", "Ana"), (files[0]["invite"], files[0]["reviewer"]))

    def test_the_last_sending_of_a_person_counts_and_strange_rows_do_not(self):
        rows = [["", "Ana", f"v1 {self.package} id1 - AAA---------", ""], ["", "Bia", f"v1 {self.package} id2 - BBB---------", ""],
                ["", "Ana", f"v1 {self.package} id1 - AAABBB------", ""], ["", "x", "oi", ""], ["", "x", f"v1 {self.package} id3 - AB", ""]]
        files, other = self.read(rows)
        self.assertEqual((2, ["id2", "id1"]), (other, [f["id"] for f in files]))
        got = pkg.summary(self.tasks, files)
        self.assertEqual((2, 3), (got["people"], got["answered_by_more_than_one"]))          # one pair, three questions

    def test_the_file_and_the_form_of_one_person_count_once(self):
        files, _ = self.read([["", "Ana", f"v1 {self.package} id1 - AAA---------", ""]])
        again = files[0] | {"answers": files[0]["answers"] | {"p02": {"send": "A"}}}
        got = pkg.summary(self.tasks, [files[0], again])
        self.assertEqual((1, "the same person was already counted"), (got["people"], got["rejected"][0]["reason"]))

    def test_the_command_reads_the_zip_and_keeps_only_who_was_invited(self):
        (self.folder / "t.json").write_text(json.dumps(self.tasks), encoding="utf-8")
        with zipfile.ZipFile(self.folder / "r.zip", "w") as z:
            z.writestr("Revisão.csv", saved([["", "Ana", f"v1 {self.package} id1 ana1 AAA---------", ""], ["", "?", f"v1 {self.package} id2 - BBB---------", ""]]))
        run = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts/human_review_package.py"), "summary", "--tasks", str(self.folder / "t.json"),
                              str(self.folder / "r.zip"), "--invites", "ana1"], capture_output=True, encoding="utf-8")
        got = json.loads(run.stdout)
        self.assertEqual((1, 1, "PILOT"), (got["people"], got["left_out_rows"], got["status"]))


if __name__ == "__main__":
    unittest.main()
