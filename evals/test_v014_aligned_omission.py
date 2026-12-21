"""A dropped unit is seen even when its words occur elsewhere in the text (v0.14, A2; I-15 ``ft-0235``).

Integral round, judge on real text: a line of dialogue vanished from a public-domain short story ("— ... —
repetiu o médico.", a repetition of an earlier line), the gate gave no signal and the small judge answered
that the candidate reproduced the original word for word. Reproduced here with invented texts: on 0.13.0rc1,
removing one line of a 644-word dialogue whose lines resemble each other gave no signal in 36 of 70 cases.
The structural check gave up whenever the dropped sentence's text still occurred somewhere in the candidate,
which is always true of a repeated line, and the word-coverage checks found the words in the other copy.

All texts here are SYNTHETIC. Controls: reordering, merging two sentences, light polishing of every line and
a reflow must stay without a ``sentence_dropped`` signal.
"""
import unittest

from voznativa.compare import compare

DIALOGUE = [
    "— Onde foi parar a lata de tinta? — perguntou Tião.",
    "— Ficou na cozinha, perto da janela.",
    "— Você é um teimoso! — repetiu Elisa.",
    "A tia Dora olhou no galpão e não achou nada.",
    "— Então alguém levou a lata sem avisar.",
    "— Ninguém levou nada, foi o vento.",
    "— Você é um teimoso! — repetiu Elisa.",
    "Lá fora, a chuva batia no galpão e o cachorro latia.",
    "— Onde foi parar o caderno azul? — perguntou a tia Dora.",
    "— Ficou na cozinha, perto da janela.",
    "Lá fora, a chuva batia na cozinha e o cachorro latia.",
    "— Amanhã a gente procura com calma, de dia.",
]

TESTIMONY = [
    "Cheguei à cooperativa às sete horas, como todo dia.",
    "O portão estava aberto, o que não era comum.",
    "Vi a caminhonete do fornecedor parada perto da balança.",
    "O portão estava aberto, o que não era comum.",
    "Liguei para o gerente, que não atendeu.",
    "Depois disso, esperei na guarita até as oito.",
]

SCRIPT = [
    "INT. COZINHA — NOITE",
    "MARTA: Você apagou a luz do quintal?",
    "JOÃO: Apaguei, mas acendeu de novo.",
    "MARTA: Você apagou a luz do quintal?",
    "JOÃO: Já disse que apaguei.",
    "Marta vai até a janela e olha para fora.",
]

ARTICLE = [
    "O estudo acompanhou 40 hortas comunitárias durante dois anos.",
    "As hortas com compostagem produziram mais folhas por canteiro.",
    "A diferença foi maior no segundo ano do acompanhamento.",
    "As hortas com compostagem produziram mais folhas por canteiro.",
    "Os autores não mediram a qualidade do solo no início.",
    "Por isso, a comparação entre bairros tem limites.",
]


def without(lines, k):
    return "\n".join(lines[:k] + lines[k + 1:])


def dropped(original, candidate):
    report = compare(original, candidate)
    return report["status"], [i for i in report["issues"] if i["code"] == "sentence_dropped"]


class DroppedRepetitionIsSeen(unittest.TestCase):
    def test_repeated_dialogue_line(self):
        status, issues = dropped("\n".join(DIALOGUE), without(DIALOGUE, 6))
        self.assertNotEqual(status, "no_deterministic_issues")
        self.assertTrue(any("teimoso" in i["sentence"] for i in issues))

    def test_near_repeated_line(self):
        status, issues = dropped("\n".join(DIALOGUE), without(DIALOGUE, 10))
        self.assertNotEqual(status, "no_deterministic_issues")
        self.assertTrue(any("chuva batia na cozinha" in i["sentence"] for i in issues))

    def test_other_genres_with_repetition(self):
        for name, lines, k in (("testimony", TESTIMONY, 3), ("script", SCRIPT, 3), ("article", ARTICLE, 3)):
            with self.subTest(genre=name):
                status, issues = dropped("\n".join(lines), without(lines, k))
                self.assertNotEqual(status, "no_deterministic_issues")
                self.assertTrue(issues, name)

    def test_every_single_line_of_the_dialogue(self):
        missed = [k for k in range(len(DIALOGUE))
                  if compare("\n".join(DIALOGUE), without(DIALOGUE, k))["status"] == "no_deterministic_issues"]
        self.assertEqual(missed, [])

    def test_sentence_next_to_a_kept_twin_is_not_read_as_merged(self):
        # R9 (news), first version of this fix: the deleted sentence shared its words with a neighbour kept
        # word for word, and was taken as merged into it
        lines = ["O debate teve três blocos.", "No primeiro bloco, os candidatos responderam a jornalistas.",
                 "No segundo bloco, os candidatos responderam uns aos outros.", "O debate terminou às onze."]
        status, issues = dropped(" ".join(lines), " ".join(lines[:2] + lines[3:]))
        self.assertNotEqual(status, "no_deterministic_issues")
        self.assertTrue(issues)

    def test_truncated_ending(self):
        status, issues = dropped("\n".join(TESTIMONY), "\n".join(TESTIMONY[:-2]))
        self.assertNotEqual(status, "no_deterministic_issues")


class LegitimateChangesStayQuiet(unittest.TestCase):
    def assertNoDrop(self, original, candidate):
        self.assertEqual(dropped(original, candidate)[1], [])

    def test_reflow(self):
        self.assertNoDrop("\n".join(DIALOGUE), " ".join(DIALOGUE))

    def test_moving_a_line(self):
        moved = TESTIMONY[:2] + TESTIMONY[4:5] + TESTIMONY[2:4] + TESTIMONY[5:]
        self.assertNoDrop("\n".join(TESTIMONY), "\n".join(moved))

    def test_merging_two_sentences(self):
        merged = ARTICLE[:1] + ["As hortas com compostagem produziram mais folhas por canteiro, e a diferença "
                                "foi maior no segundo ano do acompanhamento."] + ARTICLE[3:]
        self.assertNoDrop("\n".join(ARTICLE), "\n".join(merged))

    def test_light_polish_of_every_line(self):
        polished = [line.replace("Ficou", "Ficou lá").replace("nada.", "nada mesmo.") for line in DIALOGUE]
        self.assertNoDrop("\n".join(DIALOGUE), "\n".join(polished))


if __name__ == "__main__":
    unittest.main()
