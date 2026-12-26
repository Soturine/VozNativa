"""v0.39: ``compare`` asks about a change inside a quotation that opens in one paragraph and closes in a later one. It never fails
the text for it, because a mark somebody forgot to close reads the same."""
import unittest

from voznativa.compare import compare

BEFORE = "A feira abriu cedo, e a dona da banca explicou o preço."
QUOTED = "“O tomate subiu por causa da chuva, e o frete também subiu.\n\n“Em maio, o quilo custava 4 reais”, disse Lia Prado."
AFTER = "A banca fecha às seis da tarde, depois da limpeza."
TEXT = f"{BEFORE}\n\n{QUOTED}\n\n{AFTER}"
CHANGES = {"a word taken out": ("por causa da chuva", "por causa chuva"), "a word replaced": ("o frete também", "o seguro também"),
           "an accent": ("também", "tambem"), "a comma": ("chuva, e", "chuva e")}
# the last paragraph opens and closes, so it was a protected quotation already: one alert about it is enough
KNOWN = {"a number": ("4 reais", "7 reais"), "a word": ("o quilo custava", "o quilo valia")}


def _asked(source, candidate):
    return [i for i in compare(source, candidate)["issues"] if i["code"].startswith("maybe_quotation")]


class QuotationAcrossParagraphs(unittest.TestCase):
    def test_a_change_inside_is_a_question_and_not_a_failure(self):
        for name, (old, new) in CHANGES.items():
            with self.subTest(name):
                self.assertIn(old, TEXT)
                asked = _asked(TEXT, TEXT.replace(old, new))
                self.assertEqual([(i["severity"], i["type"], i["rewording"]) for i in asked], [("major", "quote", "maybe_quotation")])

    def test_it_says_where_the_passage_changed(self):
        self.assertIn("frete", _asked(TEXT, TEXT.replace("o frete também", "o seguro também"))[0]["near"])

    def test_a_change_already_reported_is_not_asked_again(self):
        for name, (old, new) in KNOWN.items():
            with self.subTest(name):
                report = compare(TEXT, TEXT.replace(old, new))
                self.assertEqual((report["status"], _asked(TEXT, TEXT.replace(old, new))), ("fail", []))
                self.assertIn(("span_missing", "quote"), [(i["code"], i.get("type")) for i in report["issues"]])

    def test_the_marks_taken_out(self):
        text = TEXT.replace("“Em maio", "Em maio")
        self.assertEqual([i["code"] for i in _asked(text, text.replace("“", "").replace("”", ""))], ["maybe_quotation_unmarked"])

    def test_the_passage_kept_in_another_layout(self):
        joined = TEXT.replace("subiu.\n\n“Em maio", "subiu. Em maio")
        glyphs = TEXT.replace("“", "«").replace("”", "»")
        for candidate in (TEXT, joined, glyphs, f"{QUOTED}\n\n{AFTER}\n\n{BEFORE}"):
            with self.subTest(candidate[:30]):
                self.assertEqual(_asked(TEXT, candidate), [])

    def test_joining_its_paragraphs_does_not_lose_the_quotation(self):
        report = compare(TEXT, TEXT.replace("subiu.\n\n“Em maio", "subiu. Em maio"))
        self.assertNotEqual(report["status"], "fail")
        self.assertEqual([i["severity"] for i in report["issues"] if i["code"] == "span_missing"], ["info"])
        values = TEXT.replace("por causa da chuva", "ontem, 14% em 1930")
        self.assertEqual([i["severity"] for i in compare(values, values.replace("subiu.\n\n“Em maio", "subiu. Em maio"))["issues"]
                          if i["code"] == "span_missing"], ["info"] * 4)
        # a quotation inside the quotation loses its own marks: that is still a loss
        text = TEXT.replace("o quilo custava", "o quilo, “um roubo”, custava")
        self.assertEqual(compare(text, text.replace("“um roubo”", "um roubo"))["status"], "fail")

    def test_the_prose_around_it_can_change(self):
        self.assertEqual(_asked(TEXT, TEXT.replace("depois da limpeza", "após a limpeza").replace("abriu cedo", "começou cedo")), [])

    def test_marks_put_on_the_same_words_keep_the_values(self):
        source = "Ele pagou 30 reais em 14 de maio e 30 reais em junho."
        self.assertNotEqual(compare(source, "Ele “pagou 30 reais em 14 de maio” e 30 reais em junho.")["status"], "fail")
        for lost in ("Ele “pagou 30 reais em 14 de maio” e em junho.", "Ele “pagou 40 reais em 14 de maio” e 30 reais em junho."):
            with self.subTest(lost):
                self.assertEqual(compare(source, lost)["status"], "fail")

    def test_a_quotation_inside_one_paragraph_is_reported_as_before(self):
        text = f"{BEFORE}\n\nLia disse: “O tomate subiu muito.”\n\n{AFTER}"
        report = compare(text, text.replace("subiu muito", "subiu pouco"))
        self.assertEqual([i for i in report["issues"] if i["code"].startswith("maybe_quotation")], [])
        self.assertEqual(report["status"], "fail")


if __name__ == "__main__":
    unittest.main()
