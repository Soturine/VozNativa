"""v0.86: ``rubric --plain`` is in Portuguese to the last line, and every registered rule has its sentence."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

from voznativa import rubric, standards

ROOT = Path(__file__).resolve().parent.parent
TEXT = "O lixo na rua é um problema de todos. " * 5
ENGLISH = re.compile(r"\b(?:the|and|of|with|than|written|essay|text|candidate|words|lines|or|not|zero of|points)\b", re.I)


def _table() -> dict:
    return yaml.safe_load((ROOT / "voznativa" / "data" / "standards_pt.yml").read_text(encoding="utf-8"))


class EveryRuleIsSaidInPortuguese(unittest.TestCase):
    def test_no_sentence_is_missing_and_none_is_left_over(self):
        table = _table()
        used: dict[str, set] = {"statements": set(), "notes": set(), "effects": set(), "editions": set()}
        for e in standards.load():
            if e["validity"].get("note"):
                used["editions"].add(e["validity"]["note"])
            for c in e["criteria"]:
                used["statements"].add(c["statement"])
                used["notes"] |= {c["note"]} if c.get("note") else set()
                used["effects"] |= {c["effect"]} if c.get("effect") else set()
        for group, sentences in used.items():
            self.assertEqual(sentences ^ set(table[group]), set(), group)

    def test_the_figures_are_the_same_in_both(self):
        def figures(s):
            s = re.sub(r"\d{4}-\d\d-\d\d|\b\d{1,2}/\d{1,2}/\d{4}", "", s)
            return sorted(x.replace(",", ".") for x in re.findall(r"\d+(?:[.,]\d+)?", s))
        for group in _table().values():
            for english, said in group.items():
                self.assertEqual(figures(english), figures(said), english)

    def test_every_page_is_in_portuguese(self):
        entries = standards.load()
        for e in entries:
            for kind in e["applies_to"]["document_types"][:1]:
                year = e["applies_to"].get("event_year") or (e["applies_to"].get("event_years") or [None])[0]
                profile = {"document_type": kind, "authority": e["authority"], "submission_date": str(e["validity"]["from"]), **({"event_year": year} if year else {})}
                said = rubric.page(rubric.evaluate(TEXT, profile, entries), entries)
                body = "\n".join(line for line in said.splitlines() if not line.startswith(("Vale:", "Documento oficial:")))
                with self.subTest(e["id"]):
                    self.assertIsNone(ENGLISH.search(body), body)


class ThePersonsOwnFile(unittest.TestCase):
    def test_a_sentence_without_a_line_is_shown_as_written(self):
        self.assertEqual(rubric._said("capa em couro"), "capa em couro")


if __name__ == "__main__":
    unittest.main()
