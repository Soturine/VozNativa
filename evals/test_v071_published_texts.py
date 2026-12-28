"""v0.71: the false alarms found by reading every warning of ``diagnose`` on two million words of published text, each beside the slip it must still tell."""
import unittest

from voznativa.diagnose import diagnose

FORMAL = {"register": {"value": "professional-formal"}}


def kinds(text, kind=None):
    found = [d for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]
    return [d for d in found if d["type"] == kind] if kind else {d["type"] for d in found}


class Acronyms(unittest.TestCase):
    def test_the_same_thing_said_a_little_otherwise(self):
        for first, second in (("A Liga dos Pescadores (LP)", "a Liga Mineira dos Pescadores (LP)"), ("O Centro de Integração Pública (CIP)", "o Centro de Integracao Publica (CIP)"),
                              ("O Índice de Cheia do Rio (ICR)", "o Índice de Cheias do Rio (ICR)")):
            with self.subTest(second=second):
                self.assertFalse(kinds(f"{first} abriu a sessão. Depois, {second} publicou a ata.", "acronym_redefined"))

    def test_two_things_are_still_told(self):
        self.assertTrue(kinds("O Centro de Distribuição (CD) recebeu a carga. Depois, o Controle de Despesas (CD) aprovou o frete.", "acronym_redefined"))
        self.assertTrue(kinds("O Fundo de Apoio Rural (FAR) abriu o edital. O Fórum de Artistas da Região (FAR) contestou.", "acronym_redefined"))


class Agreement(unittest.TestCase):
    def test_words_of_another_language_and_prefixes(self):
        for text in ("O grupo aprendeu a tocar os mbirangu antes da festa.", "O crédito atende as micro e pequenas empresas do vale.", "A regra vale às micro, pequenas e médias fábricas.",
                     "O decreto congela os bens dos sócios e os proíbe de viajar."):
            with self.subTest(text=text):
                self.assertNotIn("plural_agreement", kinds(text))

    def test_the_slips_are_still_told(self):
        for text in ("Chegaram as informaçõe sobre a obra.", "A loja fechou os caixa mais cedo.", "Ele leu a ata e as prova de matemática."):
            with self.subTest(text=text):
                self.assertIn("plural_agreement", kinds(text))

    def test_the_sign_language(self):
        self.assertNotIn("number_clash", kinds("O curso trata dos sinais da libras e do seu ensino."))
        self.assertIn("number_clash", kinds("O curso trata dos sinais da crianças e do seu ensino."))


class Repetition(unittest.TestCase):
    def test_a_subspecies_a_list_and_a_name(self):
        for text in ("Foram coletadas operárias de A. sexdens sexdens no pomar.", "São eles: a) o ensino na escola; e e) a formação dos mestres.", "O peixe, chamado de “cação rola rola”, vive no fundo."):
            with self.subTest(text=text):
                self.assertNotIn("repeated_word", kinds(text))
        self.assertIn("repeated_word", kinds("O peixe vive no fundo fundo do rio."))
        self.assertIn("repeated_word", kinds("O pescador disse que a rede chegou com com furos."))

    def test_captions_repeat_on_purpose(self):
        note = "Médias seguidas de mesma letra não diferem entre si pelo teste usado."
        key = "AB = adubo de boi; AC = adubo de cabra; TA = torta de algodão."
        caption = "Janeiro de 1998 a dezembro de 1999, vale do rio."
        for line in (note, key, caption):
            with self.subTest(line=line):
                self.assertFalse(kinds(f"Figura 1 Peso das mudas. {line}\n\nA colheita foi boa naquele ano.\n\nFigura 2 Altura das mudas. {line}", "repeated_sentence"))

    def test_a_passage_twice_is_one_warning(self):
        passage = "O barco saiu do cais antes da primeira luz do dia. A tripulação dormiu pouco naquela semana de chuva. O mestre anotou no diário a direção do vento."
        found = kinds(f"{passage}\n\nNinguém reparou na cópia.\n\n{passage}", "repeated_sentence")
        self.assertEqual([d["text"] for d in found], [passage])
        self.assertEqual(len(kinds("O barco saiu do cais antes da primeira luz do dia. Choveu. O barco saiu do cais antes da primeira luz do dia.", "repeated_sentence")), 1)


class OtherVoices(unittest.TestCase):
    def test_spanish_and_english_passages(self):
        for text in ("• when the judge says that that the papers will be sent to the court, it means that they are ready", "Ella escribió que en el taller hay una mesa y que todos con sus libros trabajan muy bien."):
            with self.subTest(text=text):
                self.assertFalse({"repeated_word", "plural_agreement"} & kinds("A nota do jornal saiu ontem de manhã e foi lida para os alunos, que não gostaram do que ouviram na sala.\n\n" + text))

    def test_how_a_person_spoke(self):
        self.assertNotIn("ter_existential", kinds("“O bairro mudou muito. Tem gente que nem reconhece a rua”, disse a moradora."))
        self.assertIn("ter_existential", kinds("O bairro mudou muito. Tem gente que nem reconhece a rua."))

    def test_an_answer_does_not_switch_the_tense(self):
        self.assertNotIn("tense_switch", kinds("Ele me chamou e perguntou: “então, ninguém vai sair daqui?”"))
        self.assertIn("tense_switch", kinds("Ana abriu a porta. Ana entra na sala e acende a luz."))


class Words(unittest.TestCase):
    def test_a_verb_after_its_object(self):
        for text in ("Faltou entender o que os angustia nesta fase.", "A lei do estado as distancia das outras escolas."):
            with self.subTest(text=text):
                self.assertNotIn("missing_accent", kinds(text))
        self.assertIn("missing_accent", kinds("A angustia dos alunos cresceu neste ano."))

    def test_a_word_cut_in_two(self):
        self.assertNotIn("missing_accent", kinds("Os índices de p so das aves foram iguais."))
        self.assertIn("missing_accent", kinds("Os índices so subiram no fim do ano."))

    def test_before_and_after_with_a_small_word(self):
        self.assertNotIn("written_apart", kinds("Os exames foram feitos tanto no pré quanto no pós-operatório."))
        self.assertIn("written_apart", kinds("Os exames foram feitos no período pós operatório."))


class SecondTry(unittest.TestCase):
    """What the first conference showed: each false warning beside a slip that stays."""

    def kinds(self, text):
        return [d["type"] for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]

    def check(self, kind, slips, right):
        for text in slips:
            with self.subTest(slip=text):
                self.assertIn(kind, self.kinds(text))
        for text in right:
            with self.subTest(right=text):
                self.assertNotIn(kind, self.kinds(text))

    def test_a_short_line_that_comes_back(self):
        long = "A cooperativa decidiu guardar as sementes de milho no galpão velho, porque o novo ainda não tinha telhado nem portas."
        middle = " O inverno chegou cedo. As galinhas dormiam no pomar. O moinho parou por falta de vento. "
        note = "Esta crônica faz parte da nossa série sobre moinhos."
        self.check("repeated_sentence", [long + middle + long, note + " " + note], [note + middle + note, long + middle + "A ata dizia: “" + long + "”"])

    def test_a_word_of_another_language_said_twice(self):
        self.check("repeated_word", ["O padeiro abriu a porta porta da loja.", "Ele saiu de de casa cedo.", "A politica politica da vila mudou."], ["Todos dançaram o zumba zumba até tarde.", "O homo sapiens sapiens chegou depois.", "Os mapas (Figuras 2 e e 2f) mostram o rio."])

    def test_words_in_s_that_are_singular(self):
        self.check("number_clash", ["O chefe da oficinas saiu."], ["A origem do cosmos intriga o poeta.", "Ela é fã do blues antigo."])

    def test_plural_and_what_has_none(self):
        self.check("plural_agreement", ["Os vizinho saíram cedo.", "Uma das ponte caiu."], ["Tanto os cursos online quanto os offline fecharam.", "A feira está entre os top 10 do estado.", "Eles teriam, talvez, os abandonado na estrada.", "Na loja, Mitra Das comenta a safra."])

    def test_speech(self):
        self.check("pronoun_place", ["Me parece que o rio subiu."], ["O padeiro contou: “A feira mudou tudo. Me ajudou a comprar o forno.”"])
        self.check("nos_agreement", ["Nós vai à feira."], ["Foi para todos nós era um alívio.", "Ela disse: “Nós sabe pouco disso”."])

    def test_hyphens(self):
        fixes = {d["text"]: d.get("fix") for d in diagnose("Instalei o anti-virus ontem.", {})["diagnostics"]}
        self.assertEqual(fixes.get("anti-virus"), "antivírus")
        self.check("old_hyphen", ["A anti-inflação do governo falhou. Falta infra-estrutura."], ["São medidas anti-meio ambiente.", "Estudam a co-ação dos dois remédios."])
        self.check("written_apart", ["O vira lata dormia na praça."], ["A faixa abre o disco Vira lata na Serra Azul.", "Falou do período pós segundo turno."])

    def test_a_verb_and_a_cut_word(self):
        self.check("missing_accent", ["Mediu a distancia até a serra.", "A republica completou cem anos."], ["Tudo isso nos distancia da serra.", "No jornal, Amaral republica poemas antigos.", "As perdas foram gra• ves naquele mês."])

    def test_a_row_of_clauses_and_a_plan(self):
        self.check("subject_comma", [], ["Defendo aquilo que é bom, que é justo, que é raro na vila."])
        self.check("tense_switch", [], ["A câmara aprovou duas obras em março. A maior delas começa a funcionar a partir de agosto."])

    def test_the_name_in_the_other_language(self):
        self.check("acronym_redefined", [], ["As Forças Democráticas pela Libertação de Zamora (FDLZ) saíram da serra. Depois, as Forças Democráticas de Libertação de Zamora (FDLZ) voltaram."])

    def test_spanish_does_not_date_the_text(self):
        self.check("historical_spelling", ["Elle foi ao theatro hontem com a família."], ["O portal cita a frase “ella y ellas vinieron” ao lado de “elle est partie”, sem traduzir."])

class SecondConference(unittest.TestCase):
    """What the second set of published texts showed, told of another subject."""

    def test_defect_these_say_nothing_wrong(self):
        for text in ("As barracas abriram cedo e, ao fechar, as interrompera de vez.", "Não fala da rádio, embora certamente as nutra.", "A trégua vale a partir das zero horas do dia 28.",
                     "É a renda do setor de indústrias diversas usado no cálculo.", "A falta de verba deixa o Suas dependente do prefeito.", "Houve um aumento no daquelas que confiam.",
                     "Pediu para que a ministra desse evidências do caso.", "Foi jogador de dribles cheios de manha.", "Esse percurso substancia a análise.", "O prefixo auto-designa o objeto.",
                     "Uns são assim e as outras são assado.", "Falta muitas vezes o apoio da vila.", "Condenou os réus a muitos anos de prisão.", "O lema é o do do it yourself.", "Segue dia pós dia na vila."):
            with self.subTest(text):
                self.assertEqual([], [(d["type"], d["text"]) for d in diagnose(text, FORMAL)["diagnostics"]])

    def test_control_the_slips_beside_them_are_still_said(self):
        for text, kind in (("Foi o caso dos movimento de rua.", "plural_agreement"), ("A leitura do séculos 19 cansa.", "number_clash"), ("A substancia ativa sumiu.", "missing_accent"),
                           ("Ele saiu daqui a muitos anos, foi a muito tempo.", "ha_time"), ("Falta muitas cadeiras na sala.", "verb_first")):
            with self.subTest(text):
                self.assertIn(kind, [d["type"] for d in diagnose(text, FORMAL)["diagnostics"]])

    def test_defect_a_little_more_than_a_year_ago(self):
        self.assertEqual(["há"], [d.get("fix") for d in diagnose("Defendi a tese à pouco mais de um ano.", FORMAL)["diagnostics"]])

    def test_the_kinds_that_failed_are_notes_with_no_form(self):
        for text in ("Li alguns trecho do livro.", "Surgiram ali as primeira padarias da rua.", "A leitura do séculos 19 cansa."):
            with self.subTest(text):
                (d,) = diagnose(text, FORMAL)["diagnostics"]
                self.assertEqual(("info", "suggest", None, False), (d["severity"], d["action"], d.get("fix"), d["recommend_edit"]))


if __name__ == "__main__":
    unittest.main()
