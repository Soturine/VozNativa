"""v0.76: warnings that were wrong on whole published texts, and the slips beside them that must still be seen."""
import unittest

from voznativa.diagnose import diagnose


def _found(text: str) -> list[tuple[str, str | None]]:
    return [(d["type"], d.get("fix")) for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]


class PublishedTexts(unittest.TestCase):
    def test_a_reference_is_taken_and_not_asked_for(self):
        for text in ("O cálculo adotou como referência a produção da semana anterior.", "Eles tomam como apoio a própria experiência.",
                     "Os estudos referem a duração do efeito em adultos.", "A entrega saiu, caso contrário a multa do contrato seria cobrada."):
            self.assertNotIn("singular_crase", [t for t, _ in _found(text)], text)
        for text in ("A nota se refere a duração do efeito.", "Ele é contrário a mudança da regra."):
            self.assertIn(("singular_crase", "à"), _found(text), text)

    def test_the_case_of_a_headline(self):
        for text in ("Caso é sem gravidade", "Caso é sem gravidade, disse a veterinária."):
            self.assertNotIn("subjunctive", [t for t, _ in _found(text)], text)
        self.assertIn(("subjunctive", "seja"), _found("Caso é necessário, avise a portaria."))

    def test_the_same_letters_in_another_language(self):
        text = "A Organização Mundial do Comércio (OMC) respondeu. O texto cita: « L'Organisation mondiale du commerce (OMC) a répondu »."
        self.assertNotIn("acronym_redefined", [t for t, _ in _found(text)])
        self.assertIn("acronym_redefined", [t for t, _ in _found("A Associação dos Moradores do Sul (AMS) fechou. A Agência Municipal de Saúde (AMS) abriu.")])

    def test_what_is_repeated_on_purpose(self):
        key = "TC: tomografia computadorizada; RM: ressonância magnética; DP: desvio padrão usado em todas as contas que aparecem nas tabelas do texto."
        self.assertNotIn("repeated_sentence", [t for t, _ in _found(f"{key} Os pacientes voltaram depois de um mês. {key}")])
        same = "A equipe mediu a altura das plantas duas vezes por semana durante os três meses do experimento de campo na estufa."
        self.assertIn("repeated_sentence", [t for t, _ in _found(f"{same} Os dados estão na tabela. {same}")])


if __name__ == "__main__":
    unittest.main()
