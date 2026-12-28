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

    def test_the_types_that_failed_the_second_reading_are_notes(self):
        for kind, text in (("missing_accent", "O onibus parou perto da feira ontem."), ("repeated_word", "O gerente abriu a a porta.")):
            d = next(d for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"] if d["type"] == kind)
            self.assertEqual(("info", None, True), (d["severity"], d.get("fix"), d["message"].endswith("a note only: this check is often wrong on revised text")))

    def test_what_the_second_reading_showed(self):
        silent = (("missing_accent", "A lista de espera [ja] saiu ontem e o portal [ja] mostra os nomes."), ("missing_accent", "Mandou pôr em [cinco] ordens de tejolo, [quatro] ao largo, e duas ao alto nas paredes [superfícies] concava e convexa do forno."),
                  ("missing_accent", "É uma regra que amalgama hábito, medo e costume."), ("missing_accent", "Os leitores frances reclamaram da tradução."),
                  ("repeated_word", "A letra da canção é só vogais, a a e e a a o o, do começo ao fim."), ("singular_crase", "Ouviu com calma e respeito a decisão da diretora."),
                  ("singular_crase", "O curso tem como ponto de partida a leitura do edital."), ("number_clash", "A foto circulou em grupos do whats app da rua."),
                  ("plural_agreement", "Assim entenderiam uns aos outros melhor."), ("plural_agreement", "São grupos diversos cultural, política e socialmente."),
                  ("participle_number", "O fiscal anotou qual foi/foram multado(s) na rua."), ("subjunctive", "Caso o façam estão sujeitos a multa."),
                  ("double_preposition", "Consta nos DE das disciplinas do curso."), ("near_word", "Fechamos esta seção de análise com a tabela."), ("old_hyphen", "A palavra re-volta aparece no título do livro."))
        for kind, text in silent:
            self.assertNotIn(kind, [t for t, _ in _found(text)], text)
        for kind, fix, text in (("missing_accent", None, "A lista ja saiu e todos podem ver os nomes no portal da escola."), ("missing_accent", None, "O leitor frances reclamou da tradução do livro."),
                                ("misspelling", "sociais", "Usou os meios socias para avisar a turma da mudança de sala."), ("old_hyphen", "autocrítica", "O grupo fez a auto-critica depois do jogo."),
                                ("subjunctive", "esteja", "Caso o aluno está doente, avise a escola."), ("double_preposition", "das", "Consta nos planos de das disciplinas do curso.")):
            self.assertIn((kind, fix), _found(text), text)

    def test_old_spelling_quoted_in_a_long_article(self):
        old = "Disse que o assumpto era quasi segredo."
        article = "A pesquisa leu as cartas da família e comparou as datas com os registros da igreja. " * 250
        self.assertIn("historical_spelling", [t for t, _ in _found(old)])
        self.assertNotIn("historical_spelling", [t for t, _ in _found(article + old)])


if __name__ == "__main__":
    unittest.main()
