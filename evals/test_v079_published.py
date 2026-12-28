"""v0.79: false warnings that were left on whole published texts (docs/releases/v0.79/PLAN.md)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.diagnose import diagnose


def _types(text):
    return [d["type"] for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]


class Published(unittest.TestCase):
    def test_a_passage_announced_as_a_quotation_is_not_a_repetition(self):
        said = "A oficina abriu as portas para os vizinhos do bairro e ensinou a consertar bicicletas."
        self.assertNotIn("repeated_sentence", _types(f"{said}\n\nChoveu muito.\n\nO cartaz da entrada dizia:\n\n{said}"))
        self.assertIn("repeated_sentence", _types(f"{said} Choveu muito. {said}"))

    def test_then_with_a_comma_draws_a_conclusion(self):
        self.assertNotIn("tense_switch", _types("O padeiro investiu na loja nova e perdeu dinheiro. Então, ele perde numa ponta e ganha na outra."))
        self.assertIn("tense_switch", _types("Em 1920 ele fundou o jornal e contratou dois redatores. Em 1922 vende a empresa e viaja para Lisboa. Depois voltou e abriu uma livraria."))

    def test_the_title_of_a_book_keeps_its_hyphen(self):
        self.assertNotIn("old_hyphen", _types("Ele escreveu Atividades Agro-marítimas em Portugal, livro de 1975."))
        self.assertIn("old_hyphen", _types("As atividades agro-marítimas em Portugal cresceram."))

    def test_a_spanish_sentence_gets_no_pronoun_rule(self):
        self.assertNotIn("pronoun_place", _types("Me di cuenta de que a muchas personas les pasa lo mismo porque el folklore está pensado así."))
        self.assertIn("pronoun_place", _types("Me parece que vai chover hoje à tarde."))

    def test_what_the_first_reading_showed(self):
        silent = (("plural_agreement", "Os presos cuidavam dos medida. Todos sabiam quem eram os medida. A cela dos medida ficava no fundo."),
                  ("plural_agreement", "A empresa manteve o chamado business as usual depois da crise."),
                  ("repeated_word", "O solo tinha 0,34 kg kg -1 de água na coleta."), ("repeated_word", "Queremos escola boa e tanto tanto mais para o bairro."),
                  ("missing_accent", "Ela teve uma origem que a distancia da mãe."), ("missing_accent", "O texto instancia o tipo de risco que ele corre."),
                  ("missing_accent", "Ele vive em outra e\u0301poca e lê muito sobre ela."), ("missing_accent", "Voces Bolivianas é um projeto de mídia cidadã."),
                  ("lost_crase", "Quanto os presidentes pressionam?"), ("old_hyphen", "No Sina Micro-blog, a notícia correu."), ("old_hyphen", "O nome vem de movido por si (auto-móvel) e ficou."),
                  ("written_apart", "Escolheram os finalistas em longa e curta metragens."), ("ter_existential", "A enfermeira contou: Tem mulheres que ficam inibidas [...] e saem."))
        for kind, text in silent:
            self.assertNotIn(kind, _types(text), text)
        for kind, text in (("plural_agreement", "Os vizinhos cuidavam dos cachorro da casa."), ("repeated_word", "O filho comprou um um caderno."), ("missing_accent", "A distancia entre as casas aumentou muito."),
                           ("lost_crase", "Quanto os presidentes da região, falta contar o começo."), ("misspelling", "As mídias socias mudaram a campanha."), ("ter_existential", "Tem muita gente na fila.")):
            self.assertIn(kind, _types(text), text)

    def test_a_short_piece_of_a_french_paragraph_is_french(self):
        self.assertNotIn("crase", _types("Les boulangers de la ville sont dans la rue avec les enfants et travaillent la nuit… nettement difficile à organiser."))
        self.assertIn("crase", _types("Les boulangers de la ville sont dans la rue avec les enfants et travaillent la nuit. Depois ele saiu à pé."))

    def test_what_the_second_reading_showed(self):
        silent = (("repeated_word", "O feixe tem comprimento de onda de de Broglie pequeno."), ("repeated_word", "O texto define o mérito de um/a candidato/a a dirigente de escola."), ("repeated_word", "As cargas do projétil e do elétron são Z e e, nesta ordem."),
                  ("missing_accent", "Por que o telefone trava sempre que eu digito a senha?"), ("missing_accent", "O jornal editou o texto e o republica com a permissão do autor."), ("missing_accent", "Na partitura, forte e fortissimo são conjuntos de parâmetros."),
                  ("plural_agreement", "Somos todos meio ruins no começo."), ("plural_agreement", "Eu leio os bilhetes e então os rasgo um a um."), ("plural_agreement", "Olodumare é o criador supremo dos iorubá, segundo o mito."),
                  ("old_hyphen", "O termo-chave foi filtrado pela plataforma."), ("singular_crase", "Considerou-se como cenário de referência a rotina atual do atendimento."), ("singular_crase", "Os custos tiveram como referência a última compra feita em 2024."),
                  ("singular_crase", "Os cartazes encontram adesão junto a parte do público do festival."), ("subjunctive", "O presidente disse em uma entrevista dias antes que o país não pode continuar pagando a conta."), ("nos_agreement", "O que essa dúvida reflete em nós é a negação de qualquer escolha."),
                  ("acronym_redefined", "Usamos o rendimento domiciliar per capita (RDPC) da pesquisa. Os outros estratos de renda domiciliar per capita (RDPC) vêm depois."))
        for kind, text in silent:
            self.assertNotIn(kind, _types(text), text)
        for kind, text in (("repeated_word", "Contava com 92 casos até 31 de dezembro de de 2020."), ("repeated_word", "Falou a secretária de de Gestão do Trabalho."), ("repeated_word", "Era o último cargo para para o qual concorreu."), ("missing_accent", "O municipio republica o edital com auxilio da gráfica."), ("old_hyphen", "A usina termo-elétrica parou."),
                           ("singular_crase", "O ministro também fez críticas a decisão do arcebispo."), ("singular_crase", "Os custos subiram em relação a última compra."), ("subjunctive", "Vamos sair antes que o dono pode reclamar."), ("nos_agreement", "Amanhã nós vai pagar a conta.")):
            self.assertIn(kind, _types(text), text)


if __name__ == "__main__":
    unittest.main()
