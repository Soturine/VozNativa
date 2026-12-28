"""v0.68: a word for another that looks like it, connectives, the verb that stays or goes with its number, the comma between subject and verb.
Every sentence here is invented."""
import unittest

from voznativa import nearwords
from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread

FOUND = {                                                                # sentence: (kind, what is wrong, the form offered)
    "Falta bom censo nessa reforma.": ("near_word", "censo", "senso"),
    "O filme tem duas horas, e a seção de cinema começa às oito.": ("near_word", "seção", "sessão"),
    "O perigo era eminente.": ("near_word", "eminente", "iminente"),
    "O erro passou desapercebido na gráfica.": ("near_word", "desapercebido", "despercebido"),
    "A carta põe em cheque a versão do dono.": ("near_word", "cheque", "xeque"),
    "O motorista infligiu a lei de trânsito.": ("near_word", "infligiu", "infringiu"),
    "Levei o sapato para o concerto do sapato.": ("near_word", "concerto", "conserto"),
    "Ela não quiz sair da sala.": ("near_word", "quiz", "quis"),
    "Estou a três dias sem dormir.": ("near_word", "a", "há"),
    "A medida que o rio sobe, a ponte some.": ("connective", "A medida que", "À medida que"),
    "O preço cai à medida em que a safra chega.": ("connective", "à medida em que", "à medida que"),
    "O plano mudou, haja visto o resultado da feira.": ("connective", "haja visto", "haja vista"),
    "O gerente nem se quer respondeu.": ("connective", "se quer", "sequer"),
    "As vezes ela canta no coro.": ("connective", "As vezes", "Às vezes"),
    "Saiu as pressas da padaria.": ("connective", "as pressas", "às pressas"),
    "Devem haver outros caminhos.": ("haver_modal", "Devem", "Deve"),
    "Vão haver duas festas na praça.": ("haver_modal", "Vão", "Vai"),
    "Falta dois parafusos na mesa.": ("verb_first", "Falta", "Faltam"),
    "Comprei dois pão na esquina.": ("number_noun", "dois pão", "dois pães"),
    "Três menino correram.": ("number_noun", "Três menino", "Três meninos"),
    "Eles próprio pintaram o muro.": ("number_noun", "próprio", "próprios"),
    "O barco chegou em quatro lugar.": ("number_noun", "quatro lugar", None),
    "O bilhete veio para eu.": ("pronoun_case", "eu", "mim"),
    "Precisei de algumas ajuda na mudança.": ("plural_agreement", "algumas ajuda", None),
    "Senão me engano, a feira é hoje.": ("connective", "Senão", "Se não"),
    "Já é duas horas da tarde.": ("hour_verb", "é", "são"),
    "São uma hora da tarde.": ("hour_verb", "São", "É"),
    "Se ele vim cedo, almoçamos juntos.": ("future_subjunctive", "vim", "vier"),
}
RIGHT = (
    "O censo de 2022 contou os moradores.", "Ele é um jurista eminente.", "O cheque especial venceu.", "O juiz infligiu uma pena leve.", "O concerto de piano foi lindo.",
    "Respondi a um quiz sobre aves.", "Estou a três dias da prova.", "Está a duas horas de carro daqui.", "A seção de cinema da loja fechou.", "Ela chefiou a seção de cinema do jornal.", "Quando isso não ocorreu as duas saíram.", "Já basta as empresas vizinhas não ajudar.", "Nasceram estes dois, fruto do casamento, e aqueles dois fruto do acaso.", "Cinco inicial: Ana, Bia, Caio, Davi e Eva.", "A sessão eleitoral terminou.",
    "A medida que exige registro foi vetada.", "A medida que entrou em vigor é dura.", "As vezes em que ela cantou foram poucas.", "Se quer sair, avise.", "As cegas e as surdas chegaram.",
    "Devem haver-se com o dono.", "Eles devem haver chegado.", "Vão ver as festas.", "Falta de dois parafusos atrasou a obra.", "Dois mil parafusos sumiram.",
    "Nove é três multiplicado por três.", "Foram dois ou três, quatro no máximo.", "Os três combinado com o dono saíram.", "Trinta e três vírgula cinco por cento.",
    "Vieram dois homens e eu.", "Para eu sair, falta a chave.", "Por eu ser alto, bati a cabeça.", "O jogo é às duas horas.", "A viagem é duas horas mais longa.", "O posto é 24 horas.",
    "Eu vim cedo.", "Quando vim, ele já tinha saído.", "A partir de hoje, foi tudo diferente.", "A seu pedido, foi feita a troca.", "O dono, no entanto, chegou cedo.",
    "O artigo no entanto, foi aceito.", "A meu ver, é tarde.", "Um dia, foi ao mercado.", "Todo dia, tem feira.", "Maria, foi você?", "Tem, eu acho, que esperar.",
    # what the first conference showed
    "O grupo fez um concerto no telhado do museu.", "O tráfico de carros roubados cresceu.", "Só falta os donos das duas lojas assinarem o papel.", "A praça só surgiu dois séculos depois.",
    "O vizinho contou o que aconteceu as crianças.", "Ele fez cinco pole positions.", "A loja vende três áudio livros.", "A obra da fase dois ano 2035 atrasou.", "Vamos ficar com dois visto que são baratos.",
    "Achei dois subespécie no jardim.",
    "Ele joga duas visual novels.", "O livro é considerado por muitos fundamental.", "A bola de três decisiva caiu.", "Foram dois naquele ano.", "O disco entrou no top dez britânico.", "Ela foi duas vencedor do prêmio.",
    "Exibido na seção de Cinema Mundial do festival.", "Esta incorreto, é outro modelo.", "A alguns padeiros, foi oferecido um forno.", "A dada altura, saiu o ônibus.", "A priori, tem sentido.",
    "As ruas da vila, foram encontrados três gatos.", "Sua receita é importante, que tal um livro?", "Não é porque você acha, que não é assim.",
)


def found(text, context=None):
    return [(d["type"], d["text"], d.get("fix")) for d in diagnose(text, context)["diagnostics"] if d["type"] in {k for k, *_ in FOUND.values()}]


class ReadLikeTheRightForm(unittest.TestCase):
    def test_senao_for_se_nao_is_a_negation_of_its_own(self):
        old = "Não sei por que ele não abriu a loja e que, senão me engano, fechou cedo."
        self.assertEqual(compare(old, old.replace("senão", "se não"))["status"], "no_deterministic_issues")
        self.assertEqual(compare(old, old.replace("senão me engano, ", "").replace("não abriu", "abriu"))["status"], "fail")

    def test_a_shouted_article_is_not_an_acronym(self):
        self.assertEqual(compare("AS vezes o dono sai cedo.", "Às vezes o dono sai cedo.")["status"], "no_deterministic_issues")
        self.assertEqual(compare("O OS travou ontem.", "O carro travou ontem.")["status"], "fail")


class OneWarningEach(unittest.TestCase):
    def test_defect_a_slip_that_an_older_rule_knows_is_said_once_with_its_form(self):
        for text, form in (("Há risco eminente de queda.", "iminente"), ("Li alguns trecho do livro.", None), ("Comprei muitas coisa na feira.", None)):      # v0.71: a note offers no form
            self.assertEqual([form], [d.get("fix") for d in diagnose(text)["diagnostics"]], text)


class LostPluralOfAUnit(unittest.TestCase):
    def test_a_unit_that_lost_its_plural_is_the_same_amount(self):
        for old, new in (("O sino toca duas vez por dia, e duas vilas, as duas, ouvem.", "O sino toca duas vezes por dia, e duas vilas, as duas, ouvem."),
                         ("Ganhou com seis ponto de vantagem.", "Ganhou com seis pontos de vantagem."), ("Jogaram duas vez um contra o outro.", "Jogaram duas vezes um contra o outro."), ("Fez trinta grau à tarde.", "Fez trinta graus à tarde.")):
            self.assertEqual(compare(old, new)["status"], "no_deterministic_issues", new)
        self.assertEqual(compare("Ganhou com seis ponto de vantagem.", "Ganhou com sete pontos de vantagem.")["status"], "fail")


class NearWords(unittest.TestCase):
    def test_defect_each_slip_is_seen_with_its_form(self):
        for text, expected in FOUND.items():
            with self.subTest(text):
                self.assertEqual([expected], found(text))

    def test_right_sentences_are_left_alone(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([], [(k, text[a:b], fix) for k, a, b, _, fix in nearwords.find(text)])

    def test_all_are_suggestions_and_nothing_changes_alone(self):
        for text in FOUND:
            with self.subTest(text):
                report = diagnose(text)
                self.assertEqual({"suggest"}, {d["action"] for d in report["diagnostics"] if d["type"] == FOUND[text][0]})
                self.assertEqual(text, proofread(text, report, "PROOFREAD")["text"])

    def test_the_form_offered_is_accepted_by_compare(self):
        for text, (kind, _, fix) in FOUND.items():
            with self.subTest(text):
                d = next(d for d in diagnose(text)["diagnostics"] if d["type"] == kind)
                self.assertNotEqual("fail", compare(text, text[:d["start"]] + (fix if fix is not None else text[d["start"]:d["end"]]) + text[d["end"]:])["status"])

    def test_compare_reads_both_spellings_of_a_connective_alike(self):
        for wrong, right in (("O plano parou, haja visto que faltou verba.", "O plano parou, haja vista que faltou verba."),
                             ("O plano parou, haja visto o corte.", "O plano parou, haja vista o corte."),
                             ("Senão me engano, a feira é hoje.", "Se não me engano, a feira é hoje."),
                             ("Senão houver verba, a obra para.", "Se não houver verba, a obra para.")):
            with self.subTest(wrong):
                self.assertNotEqual("fail", compare(wrong, right)["status"])
        self.assertEqual("fail", compare("Senão houver verba, a obra para.", "A obra para.")["status"])
        self.assertNotEqual("no_deterministic_issues", compare("Pague hoje, senão a loja fecha.", "Se a loja fechar, pague hoje.")["status"])

    def test_old_books_are_not_corrected(self):
        self.assertEqual([], found("Elle passou alli desapercebido, á sahida do theatro."))


if __name__ == "__main__":
    unittest.main()
