"""v0.70: compounds, hyphens of before 2009, the place of the pronoun, verbs that do not go with their subject. Every sentence here is invented."""
import unittest

from voznativa import commas, hyphens, placement
from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread

TYPES = {"written_apart", "old_hyphen", "pronoun_place", "verb_form", "subject_verb", "self_agreement", "pleonasm", "subject_comma"}
FOUND = {                                                                # sentence: [(kind, what is wrong, the form offered)]
    "A feira abre na segunda feira.": [("written_apart", "segunda feira", "segunda-feira")],
    "O recém nascido dormiu cedo.": [("written_apart", "recém nascido", "recém-nascido")],
    "Esquentei a sopa no micro ondas.": [("written_apart", "micro ondas", "micro-ondas")],
    "O anti inflamatório acabou.": [("written_apart", "anti inflamatório", "anti-inflamatório")],
    "Ela gravou um curta metragem na serra.": [("written_apart", "curta metragem", "curta-metragem")],
    "Chegamos ao meio dia.": [("written_apart", "meio dia", "meio-dia")],
    "A auto-estima dele melhorou no dia-a-dia.": [("old_hyphen", "auto-estima", "autoestima"), ("old_hyphen", "dia-a-dia", "dia a dia")],
    "Falta infra-estrutura e mão-de-obra na vila.": [("old_hyphen", "infra-estrutura", "infraestrutura"), ("old_hyphen", "mão-de-obra", "mão de obra")],
    "O co-autor fez um auto-retrato.": [("old_hyphen", "co-autor", "coautor"), ("old_hyphen", "auto-retrato", "autorretrato")],
    "Não encontrei-o na padaria.": [("pronoun_place", "encontrei-o", "o encontrei")],
    "A rua que tornou-se praça ficou linda.": [("pronoun_place", "tornou-se", "se tornou")],
    "O dono tornará-se sócio da padaria.": [("pronoun_place", "tornará-se", "se tornará")],
    "Me parece que vai chover.": [("pronoun_place", "Me parece", "Parece-me")],
    "Os vizinhos proporam outra data.": [("verb_form", "proporam", "propuseram")],
    "Nós fize-mos o bolo.": [("verb_form", "fize-mos", "fizemos")],
    "Se eu tive-se tempo, iria.": [("verb_form", "tive-se", "tivesse")],
    "Eles quer sair cedo.": [("subject_verb", "quer", "querem")],
    "Fui eu que fez o bolo.": [("subject_verb", "fez", "fiz")],
    "Ela mesmo fez o bolo.": [("self_agreement", "mesmo", "mesma")],
    "Você saíram cedo.": [("subject_verb", "saíram", None)],
    "A loja vende longas e curtas metragem.": [("written_apart", "curtas metragem", "curtas-metragens")],
    "Ele subiu para cima e dormiu.": [("pleonasm", "subiu para cima", None)],
    "O dono da padaria, chegou cedo.": [("subject_comma", ",", "")],
    "Eu acho, que o bolo queimou.": [("subject_comma", ",", "")],
}
RIGHT = (
    "A segunda feira do livro foi maior que a primeira.", "O auto do boi abriu a festa.", "O jogo foi super legal.", "Trabalhei uma hora extra ontem.", "Ele usa um micro e um tele.",
    "O sócio-fundador saiu.", "Ela trabalha ex officio.", "Os pós são de cor clara.", "Moro no quarto andar, e vice é o irmão dele.", "A peça re-formada voltou à prateleira.",
    "O anti-herói e o micro-ondas são da casa.", "Usaram um software anti-spam.", "O personagem viu Neo alegando cansaço.",
    "Encontrei-o na padaria.", "Falamo-nos ontem.", "Nesse caso criam-se dois problemas.", "É preciso não esquecer-se disso.", "Não, tornou-se tarde.", "Queria-se paz.", "Tu tocas-te na ferida.",
    "Soube-se que ele veio.", "O disco Vamo Bate Bola vendeu bem.", "Usuários como você podem ajudar.", "Os que são mais altos que ele foram chamados.", "Eles é que sabem.", "Fui eu que disse.",
    "A mãe e a turma saíram cedo.", "Vende-se pão fresco.", "Ela mesmo assim foi.", "Quanto mais melhor.", "Ele é mais bom do que mau.", "O preço subiu para cima de cem reais.",
    "O total desceu para baixo dos vinte.", "O gato subiu para cima deles.", "Oferecem-se bolos na feira.", "Vendem-se casas na serra.", "Alugam-se quartos.", "O grupo Vende-se Barcos tocou ontem.", "Essa dupla são os padeiros da vila.",
    "A banda teve um co-headliner na serra.", "A página :Curta metragem foi apagada.",
    "Se não-A é falso, então não não-A é verdadeiro.", "A rota passa pela auto-estrada/autostrada/avtocesta até a vila.", "A peça :Fui Eu que criou estreou.", "O canal Tele-cinco saiu do ar.",
    "A turma saíram cedo.", "Este pão é mais melhor.",
    "A página carece de fontes, é claramente parcial.", "O hino, foi eu que redigi.", "A mim, fica parecendo outra coisa.", "Esse sim, pode crescer.", "O dono, José, chegou cedo.", "Este forno entretanto, tem defeito.",
)


def found(text, context=None):
    return [(d["type"], d["text"], d.get("fix")) for d in diagnose(text, context)["diagnostics"] if d["type"] in TYPES]


class Hyphens(unittest.TestCase):
    def test_defect_each_slip_is_seen_with_its_form(self):
        for text, expected in FOUND.items():
            with self.subTest(text):
                self.assertEqual(expected, found(text))

    def test_right_sentences_are_left_alone(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([], found(text))

    def test_all_are_suggestions_and_nothing_changes_alone(self):
        for text in FOUND:
            with self.subTest(text):
                report = diagnose(text, {"register": {"value": "professional-formal"}})
                self.assertEqual({"suggest"}, {d["action"] for d in report["diagnostics"] if d["type"] in TYPES})
                self.assertEqual(text, proofread(text, report, "PROOFREAD")["text"])

    def test_the_form_offered_is_not_a_change_of_meaning(self):
        offered = [(text, a, b, fix) for text in FOUND for module in (hyphens, placement, commas) for _, a, b, _, fix in module.find(text) if fix is not None]
        self.assertTrue(offered)
        for text, a, b, fix in offered:
            with self.subTest(text):
                self.assertNotEqual("fail", compare(text, text[:a] + fix + text[b:])["status"])

    def test_a_prefix_is_joined_as_the_agreement_says(self):
        for pre, word, whole in (("micro", "ondas", "micro-ondas"), ("auto", "retrato", "autorretrato"), ("anti", "social", "antissocial"), ("anti", "herói", "anti-herói"), ("co", "autor", "coautor"), ("co", "herdeiro", "coerdeiro"),
                                 ("infra", "estrutura", "infraestrutura"), ("super", "resistente", "super-resistente"), ("sub", "região", "sub-região"), ("sub", "título", "subtítulo"), ("pré", "natal", "pré-natal"), ("inter", "racial", "inter-racial")):
            self.assertEqual(whole, hyphens.joined(pre, word))


class SameMeaning(unittest.TestCase):
    """What ``compare`` took for a change: found by putting each suggestion in place."""

    def test_defect_the_same_sentence_written_as_it_should(self):
        for old, new in (("Aqui pode-se ver o rio.", "Aqui se pode ver o rio."), ("Acho que deve-se evitar isso.", "Acho que se deve evitar isso."), ("Me parece que vai chover.", "Parece-me que vai chover."),
                         ("Poderia-se esperar isso.", "Poder-se-ia esperar isso."), ("Me fez parecer tolo na vila.", "Fez-me parecer tolo na vila."), ("Me causa espanto o frio.", "Causa-me espanto o frio."), ("Me fez parecer ter medo do rio.", "Fez-me parecer ter medo do rio."),
                         ("Nós poderia-mos sair cedo.", "Nós poderíamos sair cedo."), ("Não deve-mos correr.", "Não devemos correr."), ("Faria-me o favor de abrir a porta?", "Far-me-ia o favor de abrir a porta?"), ("São assuntos co-relacionados.", "São assuntos correlacionados."),
                         ("Também não pode-se deixar de ver o rio.", "Também não se pode deixar de ver o rio."), ("Defende a renda recém garantida pela lei.", "Defende a renda recém-garantida pela lei."), ("Não deixou-se de usar o forno.", "Não se deixou de usar o forno."), ("A perda deve-se à geada.", "A perda se deve à geada."),
                         ("Abriu até a meia noite.", "Abriu até a meia-noite."), ("Foi numa sexta feira, 15 de janeiro, cedo.", "Foi numa sexta-feira, 15 de janeiro, cedo."), ("A Semi-final foi hoje.", "A Semifinal foi hoje."),
                         ("A Semifinal foi hoje.", "A Semi-final foi hoje."), ("Ele é muito anti social, mas gosta de festa na vila.", "Ele é muito antissocial, mas gosta de festa na vila."),
                         ("É recordista sul americano, conquistado na duríssima prova de ontem.", "É recordista sul-americano, conquistado na duríssima prova de ontem."),
                         ("A missa é na segunda e terça feira de Páscoa.", "A missa é na segunda e terça-feira de Páscoa."), ("A placa tem 16 Bi-direcional.", "A placa tem 16 Bidirecional."),
                         ("Esta co-relação é clara.", "Esta correlação é clara."), ("Choveu na sexta feira última.", "Choveu na sexta-feira última."), ("O atraso deverá-se à geada.", "O atraso se deverá à geada."), ("Falei com um ex associado do clube.", "Falei com um ex-associado do clube."), ("O imposto rende multi-milhões de reais.", "O imposto rende multimilhões de reais.")):
            with self.subTest(new):
                self.assertEqual("no_deterministic_issues", compare(old, new)["status"])

    def test_control_what_changes_the_meaning_is_still_seen(self):
        for old, new in (("Pode-se nadar no lago.", "Deve-se nadar no lago."), ("Foi na sexta feira, 15.", "Foi na quinta-feira, 15."), ("A Semi-final foi hoje.", "A Final foi hoje."),
                         ("Rendeu 16 bi de reais.", "Rendeu 16 mi de reais."), ("O frio causa-me tosse.", "O frio evita-me a tosse."), ("Rendeu multimilhões de reais.", "Rendeu multibilhões de reais.")):
            with self.subTest(new):
                self.assertEqual("fail", compare(old, new)["status"])

    def test_defect_what_sixteen_thousand_forms_showed(self):
        for old, new in (("Acho que deva-se à geada de maio.", "Acho que se deva à geada de maio."), ("O gráfico mostra que tende-se a gastar menos.", "O gráfico mostra que se tende a gastar menos."),
                         ("A balsa opera entre 6AM e meia noite.", "A balsa opera entre 6AM e meia-noite."), ("Quarta feira estarei na vila.", "Quarta-feira estarei na vila.")):
            with self.subTest(new):
                self.assertEqual("no_deterministic_issues", compare(old, new)["status"])

    def test_control_no_form_where_it_would_not_fit(self):
        for text in ("Não agiu de má fé/dolo/etc, disse o juiz.", "O curso é presencial ou semi-presencial/b.learning.", "Pseudo porque nunca existiu.", "Não foi preciso, que a resposta veio logo."):
            with self.subTest(text):
                self.assertFalse([d for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"] if d["type"] in ("written_apart", "old_hyphen", "subject_comma")])
        self.assertEqual([None], [d.get("fix") for d in diagnose("É só isso. POderia-me ajudar?", {"register": {"value": "professional-formal"}})["diagnostics"] if d["type"] == "pronoun_place"])

    def test_defect_a_form_that_would_read_as_another_thing_is_not_offered(self):
        """The check of meaning takes "semi-duplicados" for a number and "pré-/pós processador" for a path: the warning stays, with no form."""
        for text, form in (("Encontrei dois artigos semi-duplicados na vila.", None), ("O kit traz um pré-/pós processador novo.", None), ("Comprei um auto-retrato na vila.", "autorretrato"),
                           ("A placa diz “auto-escola da vila” na porta.", "autoescola")):
            with self.subTest(text):
                self.assertEqual([form], [d.get("fix") for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]])


if __name__ == "__main__":
    unittest.main()
