"""v0.64: slips of student writing the diagnosis did not see. Every sentence here is invented."""
import re
import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread
from voznativa.text import contains_word

FOUND = {                                                                # sentence: (type, what is wrong, the form offered)
    "A ponte fechou e ainda sim o ônibus passou por ali.": ("ainda_assim", "ainda sim", "ainda assim"),
    "A festa existe a séculos na cidade.": ("ha_time", "a", "há"),
    "O bairro espera essa obra a décadas.": ("ha_time", "a", "há"),
    "Ela mora ali a algum tempo.": ("ha_time", "a", "há"),
    "Graças as doações, a escola reabriu.": ("lost_crase", "as", "às"),
    "Em relação os prazos, nada mudou.": ("lost_crase", "os", "aos"),
    "Quanto as chuvas, a previsão é boa.": ("lost_crase", "as", "às"),
    "Os livros foram destinados as escolas rurais.": ("lost_crase", "as", "às"),
    "Muitos produtores tem pouca terra.": ("plural_accent", "tem", "têm"),
    "Disseram que os alunos vem de longe.": ("plural_accent", "vem", "vêm"),
    "As caixas novas contém livros usados.": ("plural_accent", "contém", "contêm"),
    "O dono da empresas vizinhas viajou.": ("number_clash", "da empresas", None),
    "A feira parou pelo atrasos na estrada.": ("number_clash", "pelo atrasos", None),
    "Na planta, destaca-se as escolas do centro.": ("passive_agreement", "destaca-se", "destacam-se"),
    "Na reunião, criou-se algumas regras para o recreio.": ("passive_agreement", "criou-se", "criaram-se"),
    "Ontem foi realizado a contagem dos votos.": ("participle_gender", "realizado", "realizada"),
    "Os moradores de das duas ruas votaram.": ("double_preposition", "de das", "das"),
}
RIGHT = (
    "Você vai? Ainda sim.", "Ainda assim o ônibus passou.", "A viagem leva de meses a anos.", "A festa existe há séculos.", "Faltam obras a décadas de distância.",
    "Tanto os pais quanto as mães vieram.", "Os livros foram destinados às escolas.", "Esses são os grupos a que estão associados os sindicatos.", "Foram relacionadas as causas do atraso.",
    "Trataram de forma semelhante os dois bairros.", "Um dos alunos tem febre.", "As vezes tem feira na praça.", "Todos os dias tem pão.", "A venda do leite e seus derivados tem peso.",
    "A praia é mais limpa do que os rios tem sido.", "Pela simples razão de não haver troco.", "O preço do ônibus subiu.", "Ela nasceu no país vizinho.", "Destacam-se as escolas do centro.",
    "Observa-se a escola do morro.", "O pedido foi feito a mão.", "A produção de DOs cresceu.", "Pensamos em nos mudar.", "A tarefa foi entregue ao comitê.",
    "Para eles tem sido difícil.", "Ela falou de todos e tem razão.", "Todos têm sede.",
    "A obra acaba em no máximo dez dias.", "A família de dos Santos agradeceu.", "Leu a biografia de da Vinci.",
    "Os dados relativos a anos anteriores sumiram.", "Foram condenados a décadas na prisão.", "A obra está a meses ou anos do fim.", "A venda caiu em comparação a décadas anteriores.",
    "O texto pode ser proposto a votação.", "A luta terminou em no contest.", "A obra acaba em no maximo dez dias.", "A festa realizou-se dois anos depois.", "O nome é dado a anos civis especiais.", "O autor tem relacionado os dois fatos.", "A torcida da libertadores cantou.", "Os barcos por este enviados voltaram.", "O pão é feito a temperatura baixa.",
)
TYPES = {kind for kind, _, _ in FOUND.values()}


class Slips(unittest.TestCase):
    def test_defect_each_one_is_seen_once_with_its_form(self):
        for text, expected in FOUND.items():
            with self.subTest(text):
                self.assertEqual([expected], [(d["type"], d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"]])

    def test_right_sentences_are_left_alone(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([], [d for d in diagnose(text)["diagnostics"] if d["type"] in TYPES])

    def test_all_are_suggestions_and_nothing_changes_alone(self):
        for text in FOUND:
            with self.subTest(text):
                report = diagnose(text)
                self.assertEqual({"suggest"}, {d["action"] for d in report["diagnostics"]})
                self.assertEqual(text, proofread(text, report, "PROOFREAD")["text"])

    def test_the_text_with_the_form_offered_passes_the_comparison(self):
        offered = {text: fix for text, (_, _, fix) in FOUND.items() if fix}
        self.assertTrue(offered)
        for text, fix in offered.items():
            with self.subTest(text):
                at = diagnose(text)["diagnostics"][0]
                self.assertNotEqual("fail", compare(text, text[:at["start"]] + fix + text[at["end"]:])["status"])

    def test_inside_a_quotation_the_suggestion_says_it_stays(self):
        for text in ("O vizinho disse: “os barcos tem dono e nome”, e saiu.", "O cartaz dizia “fechado devido o temporal da noite”, em vermelho."):
            with self.subTest(text):
                self.assertEqual([True], ["inside a quotation" in d["message"] for d in diagnose(text)["diagnostics"]])

    def test_defect_the_first_word_of_a_list_is_not_a_name(self):
        for mark in ("* ", "- ", "1. ", "# ", ""):
            with self.subTest(mark):
                self.assertEqual("no_deterministic_issues", compare(mark + "Aplica-se os valores da tabela.", mark + "Aplicam-se os valores da tabela.")["status"])

    def test_a_word_is_found_as_the_plain_search_finds_it(self):
        for text in ("A Ana viu a banana.", "Ana_Maria veio.", "O ſol nasceu; o \u212aelvin mede.", "Não há ana2 aqui.", ""):
            for word in ("Ana", "ana", "banana", "sol", "kelvin", "Ana_Maria", "nao", "A"):
                with self.subTest(text=text, word=word):
                    self.assertEqual(re.search(rf"(?<!\w){word}(?!\w)", text, re.I) is not None, contains_word(text, word))

    def test_a_story_keeps_its_words(self):
        story = diagnose("A ponte fechou e ainda sim o ônibus passou.", {"genre": {"value": "literary", "source": "explicit"}})
        self.assertEqual(["preserve"], [d["action"] for d in story["diagnostics"]])


if __name__ == "__main__":
    unittest.main()
