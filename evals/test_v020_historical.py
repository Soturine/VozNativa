"""v0.20 C1: false alarms the historical stratum (dated speeches, 1823-1979) showed, with invented sentences.

Each case has a defect test (the false alarm is gone) and a control (the error of the same shape is still caught).
"""
import unittest

from voznativa import ptbr
from voznativa.diagnose import diagnose


def found(text: str) -> list[tuple[str, str]]:
    return [(d["type"], d["text"]) for d in diagnose(text)["diagnostics"]
            if d["type"] in ("plural_agreement", "existential_haver")]


class TodosBeforeAClitic(unittest.TestCase):
    def test_defect_todos_as_is_the_pronoun(self):
        self.assertEqual(found("O regulamento é claro, e espero que todos as cumpram."), [])
        self.assertEqual(found("As regras existem para que todas os respeitem."), [])

    def test_control_todos_os_is_still_an_article(self):
        self.assertEqual(found("Todas as viagem foram longas."), [("plural_agreement", "as viagem")])
        self.assertEqual(found("Todos os dias ele treina."), [])


class SeparatePrefix(unittest.TestCase):
    def test_defect_a_prefix_written_apart_before_a_plural(self):
        self.assertEqual(found("Os ex jogadores voltaram ao clube."), [])
        self.assertEqual(found("Desconfiava de seus pseudo amigos."), [])

    def test_control_the_noun_still_has_to_be_plural(self):
        self.assertEqual(found("Os pseudo amigo chegou."), [("plural_agreement", "Os pseudo")])


class PronominalHaver(unittest.TestCase):
    def test_defect_haver_se_is_behave(self):
        self.assertEqual(found("Os atletas se houveram bem na final."), [])

    def test_control_existential_haver_is_still_caught(self):
        self.assertEqual(found("Houveram atrasos na final."), [("existential_haver", "Houveram")])


class PartilhaTheNoun(unittest.TestCase):
    def test_defect_partilha_after_an_article_is_the_noun(self):
        for text in ("A partilha da herança demorou.", "Discutiram na partilha dos bens.", "Pediu uma partilha justa."):
            self.assertEqual([m["text"] for m in ptbr.variant_markers(text)], [], text)

    def test_control_the_verb_still_counts(self):
        self.assertEqual([m["text"] for m in ptbr.variant_markers("Ele partilha fotos com a turma.")], ["partilha"])
        self.assertEqual([m["text"] for m in ptbr.variant_markers("Vamos partilhar a conta.")], ["partilhar"])


class RepeatedBeforeACompound(unittest.TestCase):
    """v0.20 M4 (seventh conference set): "e e-mails" was a repeated word with an auto-fix that deleted the "e"."""

    def kinds(self, text):
        return [(d["type"], d["text"]) for d in diagnose(text)["diagnostics"] if d["type"] == "repeated_word"]

    def test_defect_the_second_word_starts_a_compound(self):
        self.assertEqual(self.kinds("A secretaria enviou cartas e e-mails aos alunos."), [])

    def test_control_a_doubled_word_is_still_a_slip(self):
        self.assertEqual(self.kinds("A secretaria enviou cartas e e mensagens aos alunos."), [("repeated_word", "e e")])


if __name__ == "__main__":
    unittest.main()
