"""v0.66: forms that school books list as wrong. Every sentence here is invented."""
import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread

FOUND = {                                                                # sentence: (type, what is wrong, the form offered)
    "Se ele propor outra data, aceito.": ("future_subjunctive", "propor", "propuser"),
    "Quando você ver a ponte, vire.": ("future_subjunctive", "ver", "vir"),
    "Se vocês se oporem, eu paro.": ("future_subjunctive", "oporem", "opuserem"),
    "O trem tinha chego cedo.": ("short_participle", "chego", "chegado"),
    "É necessário a presença do síndico.": ("needed_agreement", "necessário", "necessária"),
    "Tratam-se de casos raros.": ("impersonal_se", "Tratam-se", "Trata-se"),
    "Os pedidos tratam-se de rotina.": ("impersonal_se", "tratam-se", None),
    "Li o livro cujo o autor é padeiro.": ("cujo_article", "cujo o", "cujo"),
    "A briga entre eu e o vizinho acabou.": ("entre_mim", "eu", "mim"),
    "Eles saíram há dois dias atrás.": ("ago_twice", "há dois dias atrás", "há dois dias"),
    "As vendas caíram em relação há duas semanas atrás.": ("ago_twice", "há duas semanas atrás", "a duas semanas atrás"),
    "Não sei oque dizer.": ("word_division", "oque", "o que"),
    "Veja o mapa a cima.": ("word_division", "a cima", "acima"),
    "Tudo que agente faz dá certo.": ("word_division", "agente", "a gente"),
    "Os degrais da escada quebraram.": ("word_form", "degrais", "degraus"),
    "A caixa contêm pregos.": ("singular_accent", "contêm", "contém"),
    "A loja abre das 8h as 18h.": ("hour_crase", "as", "às"),
    "Ele escreveu à respeito da ponte.": ("male_crase", "à", "a"),
    "Você saiu porque?": ("why_form", "porque", "por quê"),
    "Não entendi o porque da pressa.": ("why_form", "porque", "porquê"),
    "Porque você não ligou?": ("why_form", "Porque", "Por que"),
    "Não sei aonde está a chave.": ("onde_aonde", "aonde", "onde"),
    "Vamos assistir o jogo na praça.": ("verb_government", "o", "ao"),
    "POrque a feira fechou?": ("why_form", "POrque", None),
    "Prefiro chá do que café.": ("verb_government", "do que", None),
    "O juiz assinou o mandato de prisão.": ("look_alike", "mandato", "mandado"),
    "O texto ficou mau escrito.": ("look_alike", "mau", "mal"),
    "As caixas foram vendido ontem.": ("participle_number", "vendido", "vendidos"),
    "Foi realizada duas reuniões.": ("participle_number", "Foi realizada", "Foram realizadas"),
    "Os pescadores estão tentado ajudar.": ("participle_number", "tentado", None),
}
RIGHT = (
    "Se ele vier amanhã, faremos o bolo.",
    "Ele explicou o porquê da demora.",
    "Porque se chove, como a gente faz a festa?",
    "Ela não ouve música alta.",
    "Quando ouve um barulho, o gato foge.",
    "O comprimento das penas varia.",
    "Depois de vagar pela praia, voltou.",
    "Decidiu com base em quanto ele pagou.",
    "Aonde você está indo?",
    "As peças maiores que isso têm um furo.",
    "As pessoas que a recebem têm desconto.",
    "A lei a que deve obedecer o dono é outra.",
    "Os peixes preferem águas mais quentes do que 20 graus.",
    "Estudou a distinção entre eu e o outro.",
    "Quando você quiser, me avise.",
    "Para ele propor outra data, falta tempo.",
    "Vi que, quando ela, por fim, saiu, choveu.",
    "Os alunos que o visitaram têm experiência.",
    "Eu trago a caixa e compro o pão.",
    "Ele tinha um trago de rum no copo.",
    "Faltava meia hora para o jogo.",
    "A meia ficou rasgada.",
    "A loja fica meia quadra adiante.",
    "É necessário a todos o descanso.",
    "É proibido a menores entrar.",
    "Os doentes tratam-se de manhã.",
    "Os casos tratam da herança.",
    "O dono cuja casa caiu chorou.",
    "Entre eu ficar e você sair, fico.",
    "Ficou para trás há anos.",
    "Há dois anos deixou para trás a cidade.",
    "Olhou de cima a baixo.",
    "Vendeu a baixo custo.",
    "Esperou por tanto tempo que dormiu.",
    "Concorda com tudo, não discute nada.",
    "Em quanto tempo chegamos?",
    "O agente vai chegar cedo.",
    "Ele disse que o agente tem pressa.",
    "A maioria deles têm carro.",
    "O pai e a mãe têm carro.",
    "Tanto o pai quanto ela têm carro.",
    "Trabalha das 8h às 18h.",
    "Leu as 24 horas do dia num livro.",
    "A obra dura 3 horas.",
    "Ele fez a aquarela azul.",
    "Vire à direita e siga à noite.",
    "Não veio porque choveu, entendeu?",
    "Sei o porquê da demora.",
    "Aonde você vai?",
    "Não sei aonde ela foi.",
    "O mandato de senador dura oito anos.",
    "O tráfego de carros parou.",
    "O comprimento da corda é de dois metros.",
    "O professor eminente falou.",
    "Que eles viajem cedo.",
    "O mau aluno foi embora.",
    "Ele se saiu mal no jogo.",
    "Ela ouve um rádio velho.",
    "Assistiu ao jogo na praça.",
    "A enfermeira assistiu o doente.",
    "Prefere mais luz do que tem hoje.",
    "Segue anexo o recibo.",
    "Segue em anexo a nota.",
    "Se o ver do poeta é outro, tudo bem.",
    "Ele disse que se eu quiser posso ir.",
    "Não me disse o porquê.",
    "Seja como for, vamos.",
    "Se você está bem, eu estou.",
    "O filme a que assistimos acabou.",
    "O oque é um inseto? Não: é toque.",
    "Ela fica a sós com o oboé.",
    "A que horas vêm os músicos?",
    "Ele, como os irmãos, têm razão.",
    "Não sei se você saber o nome ajuda.",
    "Tanto o pai como o filho têm barco.",
    "Aves como o pato têm penas.",
    "Sentiu a necessidade de vagar pela praia.",
    "O tráfego de pessoas e cargas cresceu.",
    "As regras a que obedecem os sócios são antigas.",
    "Porque eu sou artista, né?", "A safra levou a baixo dos preços.",
    "Gostei dela porque a princípio têm pressa todos.",
)
TYPES = {kind for kind, _, _ in FOUND.values()}


class Forms(unittest.TestCase):
    def test_defect_each_one_is_seen_with_its_form(self):
        for text, expected in FOUND.items():
            with self.subTest(text):
                self.assertEqual([expected], [(d["type"], d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"]])

    def test_right_sentences_are_left_alone(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([], [(d["type"], d["text"]) for d in diagnose(text)["diagnostics"] if d["type"] in TYPES])

    def test_all_are_suggestions_and_nothing_changes_alone(self):
        for text in FOUND:
            with self.subTest(text):
                report = diagnose(text)
                self.assertEqual({"suggest"}, {d["action"] for d in report["diagnostics"]})
                self.assertEqual(text, proofread(text, report, "PROOFREAD")["text"])

    def test_the_form_offered_is_accepted_by_compare(self):
        offered = [(text, wrong, fix) for text, (_, wrong, fix) in FOUND.items() if fix]
        self.assertTrue(offered)
        for text, wrong, fix in offered:
            with self.subTest(text):
                self.assertNotEqual("fail", compare(text, text.replace(wrong, fix, 1))["status"])


class WhatCompareReads(unittest.TestCase):
    """The form that ``diagnose`` offers must not read as a change of meaning."""

    def test_a_question_asks_for_a_cause_and_does_not_state_one(self):
        for wrong, right in (("Porque a feira fechou?", "Por que a feira fechou?"), ("Ele perguntou: porque a feira fechou?", "Ele perguntou: por que a feira fechou?"),
                             ("A feira fechou porque?", "A feira fechou por quê?")):
            with self.subTest(wrong):
                self.assertEqual("no_deterministic_issues", compare(wrong, right)["status"])

    def test_defect_a_cause_that_is_lost_still_fails(self):
        for before, after in (("Ele saiu porque chovia.", "Ele saiu. Chovia."), ("A feira fechou devido àquela obra.", "A feira fechou. Havia aquela obra.")):
            with self.subTest(before):
                self.assertEqual("fail", compare(before, after)["status"])

    def test_the_plural_of_a_marker_reads_like_its_singular(self):
        for wrong, right in (("Os preços estão ligado à safra.", "Os preços estão ligados à safra."), ("Os lucros são garantido pelo dono.", "Os lucros são garantidos pelo dono."),
                             ("As feiras foram malsucedida.", "As feiras foram malsucedidas.")):
            with self.subTest(wrong):
                self.assertNotEqual("fail", compare(wrong, right)["status"])

    def test_devido_aquela_with_the_accent_is_still_a_cause(self):
        self.assertEqual("no_deterministic_issues", compare("A feira parou devido a aquela obra.", "A feira parou devido àquela obra.")["status"])
        self.assertEqual("no_deterministic_issues", compare("Ela levou aquela caixa.", "Ela levou uma caixa.")["status"])

    def test_words_in_a_title_get_no_form(self):
        for text in ("Ele gravou a canção Aonde Está Você em maio.", "Ele gravou Há Dez Mil Anos Atrás em maio."):
            with self.subTest(text):
                self.assertEqual([], [d for d in diagnose(text)["diagnostics"] if d["type"] in TYPES])


if __name__ == "__main__":
    unittest.main()
