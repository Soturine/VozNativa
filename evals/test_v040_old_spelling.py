"""v0.40: a word in old spelling and the same word in the spelling of today are one word for the meaning, and a change for the reader."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from voznativa.compare import compare
from voznativa.oldspelling import period_spelling, same_word

LETTER = ("Chegou hontem a pharmacia nova, com seos vidros e balanças. O doutor Belmiro affirma que ha remedio para tudo no Brazil, "
          "menos para os dezóito annos do coronnel. O theatro ainda não abrio.")
UPDATED = ("Chegou ontem a farmácia nova, com seus vidros e balanças. O doutor Belmiro afirma que há remédio para tudo no Brasil, "
           "menos para os dezoito anos do coronel. O teatro ainda não abriu.")


def found(original, candidate, *protect):
    report = compare(original, candidate, protect)
    return report["status"], {i["code"]: i for i in report["issues"] if i["severity"] in ("critical", "major")}


class SameWord(unittest.TestCase):
    def test_the_same_word_in_a_later_spelling(self):
        for old, new in (("pharmacia", "farmácia"), ("hontem", "ontem"), ("abrio", "abriu"), ("ha", "há"), ("animaes", "animais"), ("n'uma", "numa"),
                         ("chamão", "chamam"), ("machina", "máquina"), ("acção", "ação"), ("Brazil", "Brasil"), ("cincoenta", "cinquenta")):
            with self.subTest(old=old):
                self.assertTrue(same_word(old, new))

    def test_another_word_is_not_a_spelling(self):
        for old, new in (("cem", "sem"), ("esta", "está"), ("pais", "país"), ("concerto", "conserto"), ("passo", "paço"), ("elle", "ela"),
                         ("comprido", "cumprido"), ("acharão", "acharam"), ("acharaõ", "acharam"), ("Maria", "Mario"), ("casa", "caça")):
            with self.subTest(old=old):
                self.assertFalse(same_word(old, new))


class Compare(unittest.TestCase):
    def test_updated_spelling_is_one_question_that_lists_the_words(self):
        status, issues = found(LETTER, UPDATED)
        self.assertEqual((status, set(issues)), ("review_required", {"spelling_modernized"}))
        pairs = {tuple(p) for p in issues["spelling_modernized"]["pairs"]}
        self.assertLessEqual({("hontem", "ontem"), ("ha", "há"), ("remedio", "remédio"), ("Brazil", "Brasil"), ("dezóito", "dezoito")}, pairs)

    def test_only_the_accents_of_an_old_text_are_a_question_too(self):
        """The live session of v0.39: "ha remedio" became "há remédio" and nothing was said."""
        status, issues = found(LETTER, LETTER.replace("ha remedio", "há remédio"))
        self.assertEqual((status, set(issues)), ("review_required", {"spelling_modernized"}))

    def test_a_real_change_is_still_named_and_cites_the_original_as_written(self):
        for old, new in (("dezoito anos", "dezenove anos"), ("ainda não abriu", "já abriu"), ("no Brasil", "no Chile")):
            with self.subTest(new=new):
                self.assertIn(old, UPDATED)
                self.assertEqual(found(LETTER, UPDATED.replace(old, new))[0], "fail")
        report = compare(LETTER, UPDATED.replace("no Brasil", "no Chile"))
        for issue in report["issues"]:
            for sentence in [(issue.get("location") or {}).get("source_sentence")] + [issue.get("source_sentence")]:
                if sentence:
                    self.assertIn(sentence, LETTER)

    def test_a_quotation_and_a_protected_term_keep_their_spelling(self):
        said = "O auto diz: “elle affirma que nada houve hontem”. A villa toda soube na mesma tarde pelo pharmaceutico."
        self.assertEqual(found(said, said.replace("elle affirma", "ele afirma").replace("hontem", "ontem"))[0], "fail")
        self.assertEqual(found(LETTER, LETTER.replace("pharmacia", "farmácia"), "pharmacia")[0], "fail")

    def test_text_of_today_is_left_as_it_was(self):
        for a, b in (("Voce tambem nao veio, mas ja sabia.", "Você também não veio, mas já sabia."),
                     ("Foi uma idéia antiga, e a assembléia aprovou.", "Foi uma ideia antiga, e a assembleia aprovou.")):
            with self.subTest(a=a):
                self.assertEqual(compare(a, b)["status"], "no_deterministic_issues")

    def test_a_name_with_another_spelling_is_a_question_again(self):
        """Since v0.14 a second function of the same name hid the one that knew "sh"."""
        self.assertEqual(found("O templo de Shiva fica na serra.", "O templo de Siva fica na serra.")[0], "review_required")


class PeriodSpelling(unittest.TestCase):
    def test_what_was_in_use_and_what_nobody_wrote(self):
        r = period_spelling(LETTER)
        self.assertLessEqual({"hontem", "pharmacia", "seos", "affirma", "ha", "remedio", "theatro", "abrio"}, set(r["in_use"]))
        self.assertEqual([(s["word"], s["near"][0]) for s in r["not_found"]], [("coronnel", "coronel")])

    def test_older_letters_other_accents_and_rare_short_words_are_not_suspicions(self):
        text = "O seruo escreueo as palauras num liuro de hontem, cousa diffícil ao homẽ da ſerra; a gréta do abal ficou."
        self.assertEqual(period_spelling(text)["not_found"], [])

    def test_the_command_says_it_for_an_old_year_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.txt"
            path.write_text(LETTER, encoding="utf-8")

            def run(*flags):
                done = subprocess.run([sys.executable, "-m", "voznativa", "atlas", "orthography", str(path), *flags], capture_output=True)
                return json.loads(done.stdout.decode("utf-8"))
            self.assertEqual(run("--year", "1911")["period_spelling"]["not_found"][0]["word"], "coronnel")
            self.assertIn("period_spelling", run())
            self.assertNotIn("period_spelling", run("--year", "2020"))


if __name__ == "__main__":
    unittest.main()
