"""v0.49: `compare --plain` tells the alerts in everyday Portuguese, none added and none hidden; the JSON record does not change."""
import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from voznativa import compare as engine
from voznativa.cli import main
from voznativa.compare import compare
from voznativa.plain import _MARKS, _WHAT, EXCERPT, page
from voznativa.signals import lexicon

SOURCE = "A feira de orquídeas abre às 9h no parque. A chuva pode atrapalhar a montagem. O viveiro doou 40 mudas."
CODE = re.compile(r"\b[a-z]+_[a-z_]+\b|\b(?:marker|critical|major|review|fail)\b")


def told(candidate, source=SOURCE, asked=False):
    return page(compare(source, candidate, omission_allowed=asked), asked)


class ThePage(unittest.TestCase):
    def test_a_value_that_changed_comes_first_with_the_two_sides(self):
        said = told(SOURCE.replace("9h", "10h"))
        self.assertTrue(said.startswith("REPROVADO"))
        first = said.split("Conserte: ")[1].split("\n\n")[0]
        self.assertIn('está no original e não no texto: "9h"', first)
        self.assertIn('está no texto e não no original: "10h"', first)

    def test_a_claim_that_changed_shows_the_word_and_the_two_sentences(self):
        said = told(SOURCE.replace("pode atrapalhar", "vai atrapalhar"))
        self.assertIn('força da afirmação (certeza, possibilidade, obrigação): saiu "pode"', said)
        self.assertIn("no original: \"A chuva pode atrapalhar a montagem.\" | no texto: \"A chuva vai atrapalhar a montagem.\"", said)

    def test_the_excerpt_shows_the_word_even_at_the_end_of_a_long_sentence(self):
        long = "A associação dos produtores de flores da serra, " + "que reúne viveiros de muitos lugares diferentes, " * 6 + "disse que a chuva pode atrapalhar a feira."
        said = told(long.replace("pode atrapalhar", "vai atrapalhar"), source=long)
        self.assertIn("a chuva pode atrapalhar", said)
        self.assertTrue(all(len(q) <= EXCERPT + 2 for q in re.findall(r'"([^"]*)"', said)))

    def test_the_excerpt_of_a_long_sentence_shows_where_the_two_sides_differ(self):
        """v0.49: the first conference showed only the beginning of the original, and the change was at its end."""
        long = ("A associação reúne viveiros de serra, produtores de mudas, floricultores de quatro municípios, dois jardins botânicos, uma escola agrícola "
                "e um colecionador, incluído na lista por ter sido apresentado aos sócios pelo antigo tesoureiro da associação.")
        text = "O colecionador entrou na lista por ter se apresentado aos sócios da associação."
        swapped = {"code": "role_or_order_swapped", "severity": "major", "location": {"source_sentence": long, "candidate_sentence": text}}
        for issue in ({**swapped, "pivot": "apres"}, swapped):               # with the word the alert is about, and without it
            with self.subTest(pivot=issue.get("pivot")):
                said = page({"status": "review_required", "issues": [issue]})
                self.assertIn("por ter sido apresentado aos sócios", said)
                self.assertIn(text, said)
        self.assertIn('antes e depois de "apresentado"', page({"status": "review_required", "issues": [{**swapped, "pivot": "apres"}]}))

    def test_with_points_open_the_last_line_does_not_say_that_nothing_changed(self):
        said = told(SOURCE + " O jardim botânico empresta ferramentas, vasos e adubo aos expositores estreantes.")
        self.assertTrue(said.startswith("CONFERIR"), said[:40])
        self.assertNotIn("não achei fato mudado", said)
        self.assertTrue(said.endswith('confira este trecho: "…". A comparação não garante o sentido.'), said[-120:])

    def test_no_alert_is_hidden(self):
        """Every critical and major alert has its phrase in the page."""
        candidate = "O viveiro vendeu 70 vasos. A feira não abre às 8h, segundo o prefeito, por causa da chuva. Vá cedo e leve a família."
        report = compare(SOURCE, candidate)
        from voznativa.plain import _what
        said = page(report)
        loud = [issue for issue in report["issues"] if issue["severity"] != "info"]
        self.assertGreaterEqual(len(loud), 5)
        for issue in loud:
            self.assertIn(_what(issue) if issue["code"] not in ("span_missing", "span_added", "span_repeated") else issue["text"], said)

    def test_the_words_are_not_the_tool_s(self):
        for candidate in (SOURCE.replace("9h", "10h"), "O viveiro vendeu 70 vasos, e a feira não abre.", SOURCE.replace("doou", "entregou"), SOURCE):
            self.assertNotRegex(told(candidate), CODE)

    def test_a_quotation_that_was_rewritten_is_called_a_quotation(self):
        source = 'O viveirista contou: "a gente rega de manhã e reza de tarde para não gear nas mudas novas". A feira abre no sábado.'
        said = told(source.replace("reza de tarde", "pede à tarde"), source=source)
        self.assertIn("citação: as palavras entre aspas não são mais as da pessoa citada", said)
        self.assertIn("reza de tarde", said)

    def test_who_said_it_comes_before_what_a_rewriting_always_sets_off(self):
        source = "O viveiro doou 40 mudas à escola da vila. A feira de orquídeas pode atrasar uma semana."
        said = told("Segundo a prefeita, as mudas doadas somam 40. Traga água, chapéu e disposição para caminhar bastante.", source=source)
        self.assertLess(said.index("quem disse"), said.index("trecho do original sem par"))
        self.assertNotIn("Na maioria", said)

    def test_what_the_request_lets_out_is_listed_apart(self):
        said = told("A feira de orquídeas abre às 9h no parque.", asked=True)
        self.assertIn('Ficou de fora, como o pedido permite: "40"', said)
        self.assertNotIn("Conserte", said)

    def test_the_end_of_the_reply_never_promises_the_meaning(self):
        for candidate, end in ((SOURCE.replace("9h", "10h"), "falta conferir"), (SOURCE.replace("doou", "entregou"), "não garante o sentido"), (SOURCE, "igual ao original")):
            self.assertIn(end, told(candidate).splitlines()[-1])

    def test_every_status_has_a_first_line_and_an_end(self):
        for status in ("identical", "fail", "review_required", "no_deterministic_issues", "human_review_claimed", "accepted_by_llm", "accepted_by_human"):
            lines = page({"status": status, "issues": []}).splitlines()
            self.assertTrue(lines[0] and lines[-1], status)


class TheVocabulary(unittest.TestCase):
    def test_every_alert_the_engine_writes_has_a_phrase(self):
        source = "".join(Path(engine.__file__).with_name(f).read_text(encoding="utf-8") for f in ("compare.py", "discourse.py"))
        codes = set(re.findall(r'_issue\(\s*"([a-z_]+)"', source)) | set(re.findall(r'"code": "([a-z_]+)"', source)) | {"recipient_changed", "recipient_dropped"}
        self.assertEqual(sorted(codes - set(_WHAT)), [])

    def test_every_category_of_marker_has_a_name(self):
        silent = {"metadiscourse", "negation_concord", "idiom"}                 # informational: never shown
        self.assertEqual(sorted(set(lexicon()["categories"]) - set(_MARKS) - silent), [])

    def test_an_unknown_alert_is_told_and_not_dropped(self):
        said = page({"status": "fail", "issues": [{"code": "something_new", "severity": "critical", "message": "a thing happened"}]})
        self.assertIn("outro ponto a conferir: a thing happened", said)


class TheCommand(unittest.TestCase):
    def test_the_exit_code_and_the_json_do_not_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp, "a.txt"), Path(tmp, "b.txt")
            a.write_text(SOURCE, encoding="utf-8")
            b.write_text(SOURCE.replace("9h", "10h"), encoding="utf-8")
            said = {}
            for flag in ((), ("--plain",)):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(main(["compare", str(a), str(b), *flag]), 1)
                said[flag] = out.getvalue()
        self.assertEqual(json.loads(said[()]), json.loads(json.dumps(compare(SOURCE, SOURCE.replace("9h", "10h")))))
        self.assertTrue(said[("--plain",)].startswith("REPROVADO"))


@unittest.skipUnless((ROOT / "SKILL.md").exists(), "the wheel has no SKILL.md at the root")
class TheSkill(unittest.TestCase):
    def test_the_everyday_steps_ask_for_the_plain_page(self):
        essential = re.search(r"## O essencial.*?(?=\n## )", (ROOT / "SKILL.md").read_text(encoding="utf-8"), re.S).group(0)
        for command in re.findall(r"`\$VN compare [^`]+`", essential):
            self.assertIn("--plain", command)
        self.assertIn("**A resposta à pessoa**", essential)
        self.assertNotIn("o texto, o status e o relatório", essential)


if __name__ == "__main__":
    unittest.main()
