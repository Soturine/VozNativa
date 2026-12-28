"""v0.73: a word put in the place of its opposite. The sentences are invented."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

from voznativa.compare import compare
from voznativa.opposites import _PAIRS, _forms, _table, turned

ROOT = Path(__file__).resolve().parents[1]


def asked(before: str, after: str, **how) -> list[tuple[str, str]]:
    return [(i["before"], i["after"]) for i in compare(before, after, **how)["issues"] if i["code"] == "opposite_word"]


class Opposites(unittest.TestCase):
    def test_defect_the_opposite_in_the_same_place_is_asked_about(self):
        for text, one, other in (("O vereador votou {} obra da ponte.", "a favor da", "contra a"), ("O júri considerou o réu {} do furto.", "culpado", "inocente"),
                                 ("A peça foi {} recebida pelo público.", "bem", "mal"), ("O documento é {}, disse o perito.", "verdadeiro", "falso"),
                                 ("O preço do pão continua {} na vila.", "alto", "baixo"), ("Choveu {} na serra em abril.", "muito", "pouco"),
                                 ("A venda do terreno foi {}.", "legal", "ilegal"), ("O caminho da serra é {} à noite.", "seguro", "perigoso"),
                                 ("O prefeito {} a obra no jornal.", "defendeu", "atacou")):
            for before, after in ((one, other), (other, one)):
                with self.subTest(f"{before} -> {after}"):
                    report = compare(text.format(before), text.format(after))
                    self.assertEqual(1, len([i for i in report["issues"] if i["code"] == "opposite_word"]))
                    self.assertEqual("review_required", report["status"])

    def test_control_the_same_said_the_other_way_is_not(self):
        for before, after in (("O pão ficou mais caro.", "O pão ficou menos barato."), ("O pão da vila é mais caro.", "O pão da vila é menos barato."), ("Não é fácil chegar lá.", "É difícil chegar lá."), ("Ana chegou antes de Rui.", "Rui chegou depois de Ana."),
                              ("Os fornos eram ineficientes na vila.", "Os fornos eram pouco eficientes na vila."), ("Falta respeito com a praça.", "Há desrespeito com a praça."),
                              ("O conserto saiu dois dias depois da chuva.", "Dois dias antes, a chuva tinha caído."), ("O conserto terminou cedo.", "O conserto não terminou tarde.")):
            with self.subTest(after):
                self.assertEqual([], asked(before, after))

    def test_control_what_the_source_says_somewhere_else_is_not(self):
        source = "Para as famílias de renda alta, o pão subiu 2%. Para as de renda baixa, o pão subiu 5%."
        self.assertEqual([], asked(source, "O pão subiu 5% para as famílias de renda baixa e 2% para as de renda alta."))

    def test_defect_it_is_seen_in_a_summary_and_against_a_quotation(self):
        source = "A feira durou três dias. O padeiro disse: “Tenho uma relação forte com a vila e com os pescadores.” Choveu no domingo, e o rio subiu."
        self.assertEqual([("forte", "fraca")], asked(source, "O padeiro disse que tem uma relação fraca com a vila.", omission_allowed=True))

    def test_control_a_quotation_of_the_text_is_not_read(self):
        self.assertEqual([], asked("A placa dizia “rua segura à noite” na ponte.", "A placa dizia “rua perigosa à noite” na ponte."))

    def test_control_a_longer_word_is_not_always_the_denial(self):
        for before, after in (("O valor posto na conta subiu.", "O valor imposto na conta subiu."), ("O grupo formado na vila saiu.", "O grupo informado na vila saiu."),
                              ("As contas aparecerão na vila.", "As contas iaparecerão na vila.")):
            with self.subTest(after):
                self.assertEqual([], turned(before, after))

    def test_the_message_does_not_depend_on_the_order_of_a_set(self):
        """A date in English inside an English passage: blanked before the passage, it left the passage in the text of the source."""
        source = ("O barco saiu do porto. Os dias foram frios.\nThe harbour was closed on January 15, 2025 for 5 days and the boats stayed there "
                  "with the crew of the ship.\nO porto abriu 5 vezes. Dias depois, fechou.")
        code = ("import sys, json; from voznativa.compare import compare; "
                "print(json.dumps(compare(sys.argv[1], sys.argv[2], omission_allowed=True)['issues'], sort_keys=True))")
        said = {subprocess.run([sys.executable, "-c", code, source, "O porto ficou fechado por 5 dias."], capture_output=True, text=True, check=True,
                               cwd=ROOT, env={**os.environ, "PYTHONHASHSEED": str(seed)}).stdout for seed in range(5)}
        self.assertEqual(1, len(said))

    def test_the_list_is_well_written(self):
        self.assertEqual(["rico", "ricos", "rica", "ricas"], sorted(_forms("ric[oa]s?"), key=["rico", "ricos", "rica", "ricas"].index))
        self.assertNotIn("", _table())
        for line in _PAIRS.strip().splitlines():
            with self.subTest(line):
                one, other = line.lstrip("~").split(" = ")
                self.assertFalse(set(_forms(one)) & set(_forms(other)))
                self.assertTrue((line + "=").isascii())


if __name__ == "__main__":
    unittest.main()
