"""v0.93: what made diagnose wrong in scientific articles: an interview copied into the text, a quotation of an old book, an acronym explained in two languages, a pronoun taken for an article."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from voznativa.diagnose import diagnose

PLAIN = "O levantamento reuniu documentos do arquivo municipal e comparou as plantas das duas margens do canal. As medidas foram repetidas em três estações do ano, com o mesmo aparelho e na mesma altura da régua. "
FORMAL = {"register": {"value": "professional-formal"}}


def kinds(text: str) -> list[str]:
    return [d["type"] for d in diagnose(text, FORMAL)["diagnostics"] if d["type"] != "repeated_sentence"]            # the filler of article() repeats itself


def article(passage: str) -> str:
    return PLAIN * 9 + "\n\n" + passage + "\n\n" + PLAIN * 9


class Interviews(unittest.TestCase):
    def test_what_the_interviewed_said_is_left_alone(self):
        for said in ("Quando a cheia veio, nós tinha um barco só, e o meu avô remava. Meu pai consertava as rede de noite (Barqueiro 4).",
                     "Eu falei pra ela: tem que deixar o remo pra mim levar, né. A gente se virava (E7).",
                     "“Os barco pequeno vira fácil, tem que saber” (Jandira).",
                     "Isso faz tempo, há muitos anos atrás, eu nem era casada, meu marido pescava (P3)."):
            with self.subTest(said):
                self.assertEqual(kinds(article(said)), [])

    def test_who_writes_the_article_is_corrected(self):
        for wrote in ("Nesse caso, os barco pequeno viram com facilidade no canal.", "Há muitos anos atrás, a margem era ocupada por olarias.", "Nós tinha apenas um aparelho disponível para as medidas."):
            with self.subTest(wrote):
                self.assertTrue(kinds(article(wrote)))

    def test_a_short_text_is_corrected(self):
        self.assertIn("nos_agreement", kinds("Quando a cheia veio, nós tinha um barco só, e o meu avô remava (Barqueiro 4)."))


class OldBooks(unittest.TestCase):
    def test_an_accent_in_an_old_quotation(self):
        self.assertEqual(kinds("O relator de 1851 lamenta “a pouca satisfactoria relação do numero de barcos com o da outra margem”, sem dar as contas."), [])
        self.assertIn("accent_in_context", kinds("O relator lamenta “a pequena relação do numero de barcos com o comércio da vila”, sem dar as contas."))


class Acronyms(unittest.TestCase):
    def test_the_same_thing_in_two_languages(self):
        for text in ("As revistas estão no Directory of Open Access Journals (DOAJ). A busca usou o Diretório of Open Access Journals (DOAJ) em maio.",
                     "O Programa Nacional de Hortas Escolares (PNHE) começou em 2004. Cabe ao ministério atualizar os Programas Nacionais de Hortas Escolares (PNHE)."):
            with self.subTest(text):
                self.assertNotIn("acronym_redefined", kinds(text))

    def test_two_things_with_one_acronym(self):
        self.assertIn("acronym_redefined", kinds("O Plano Municipal de Saneamento (PMS) saiu em 2012. A Pesquisa Mensal de Serviços (PMS) mede outra coisa."))


class Pronouns(unittest.TestCase):
    def test_as_before_a_verb(self):
        for text in ("O vento junta as folhas secas e as dispersa a cada manhã.", "A rampa facilita a entrada das crianças, enquanto as dificulta para o cuidador."):
            with self.subTest(text):
                self.assertNotIn("plural_agreement", kinds(text))
        self.assertIn("plural_agreement", kinds("O vento levou as folha para o canal."))

    def test_among_them(self):
        self.assertEqual(kinds("Nos dois bairros, as diferenças entre eles serão sempre ressaltadas pelo jornal."), [])
        self.assertIn("participle_gender", kinds("No fim do ano, eles serão ressaltadas pelo jornal."))


class Government(unittest.TestCase):
    def test_a_compound_tense_and_a_quality_given(self):
        for text in ("É possível que os alunos tenham associado os conceitos ao desenho.", "Vários fatores podem tornar relativas as medidas de distância."):
            with self.subTest(text):
                self.assertNotIn("lost_crase", kinds(text))
        self.assertIn("lost_crase", kinds("As medidas relativas as margens do canal foram refeitas."))


class OtherLanguages(unittest.TestCase):
    def test_a_word_of_another_language(self):
        for text in ("O livro reúne ensaios sobre speculative fiction, string figures e so far.", "A ação, ou praxis, é o centro da teoria."):
            with self.subTest(text):
                self.assertNotIn("missing_accent", kinds(text))
        self.assertIn("missing_accent", kinds("Ele so veio porque o barco atrasou."))


class SecondList(unittest.TestCase):
    """What the first conference showed, each with a pair that must go on being said."""

    def test_who_was_interviewed_by_name_and_kinship(self):
        for said in ("Eles chega de barco e leva as rede toda, né, e eu fico olhando da minha porta (Marlene, avó de Davi).",
                     "Me ensinaram na beira do canal. Meu pai tinha dois remo, eu usava o menor (Ex-barqueira 2, Porto Velho)."):
            with self.subTest(said):
                self.assertEqual(kinds(article(said)), [])
        self.assertIn("plural_agreement", kinds(article("Os barco da margem norte foram contados duas vezes (Tabela 2, anexo).")))

    def test_what_was_copied_between_quotation_marks(self):
        self.assertEqual(kinds(article("Um dos comentários na página do porto dizia “Não mando as foto do barco vira lata”.")), [])
        self.assertIn("plural_agreement", kinds(article("O autor não mandou as foto do barco.")))

        self.assertEqual(kinds(article("O capítulo chama de “re-ação” o que fizeram os barqueiros.")), [])

    def test_the_form_is_right_where_it_stands(self):
        for text, kind in (("A seção de análise dos dados descreve as medidas do canal.", "near_word"), ("A terceira dimensão, de nível micro-meso, trata das oficinas.", "old_hyphen"),
                           ("O mapa do canal evidencia que as áreas baixas alagam primeiro.", "accent_in_context"),
                           ("Mostra-se como influencia e é influenciado pelas marés.", "missing_accent"), ("Seus filhos e elas foram submetidos a exame.", "participle_gender"),
                           ("A estes devo as primeiras medidas do canal.", "plural_agreement"), ("O casco alinha as tábuas de cima com os debaixo.", "plural_agreement"),
                           ("Propõe uma abertura de canais das margens capaz de levar água à vila.", "same_plural"), ("Embora parte dos barqueiros das vilas viva em casas de madeira, há obras.", "same_plural"),
                           ("As famílias receberam como fonte de resistência a ajuda da cooperativa.", "singular_crase"), ("O projeto foi submetido a rigorosa análise do comitê.", "singular_crase"),
                           ("As ondas (e’ lateral e e’ septal) foram medidas.", "repeated_word")):
            with self.subTest(text):
                self.assertNotIn(kind, kinds(text))

    def test_the_slip_is_still_seen(self):
        for text, kind in (("A seção de terapia começa às nove.", "near_word"), ("O infra-som foi medido.", "old_hyphen"), ("Falta a evidencia do vazamento.", "accent_in_context"),
                           ("Ao contrario do previsto, a maré baixou.", "missing_accent"), ("Elas foram submetidos a exame.", "participle_gender"),
                           ("O apoio é essencial, devido a falta de barcos na vila.", "singular_crase")):
            with self.subTest(text):
                self.assertIn(kind, kinds(text))

    def test_with_a_verb_ahead_a_person_decides(self):
        for text, action in (("O atraso ocorreu devido as medidas deste canal serem qualitativas.", "suggest"), ("O atraso ocorreu devido as chuvas de março.", "auto_fix")):
            with self.subTest(text):
                self.assertEqual([d["action"] for d in diagnose(text, FORMAL)["diagnostics"] if d["type"] == "devido_a"], [action])

    def test_one_word_and_not_a_hyphen(self):
        self.assertEqual([d["fix"] for d in diagnose("Seguiu passos pré determinados e um plano pré estabelecido, na fase pré operatória.", FORMAL)["diagnostics"] if d["type"] == "written_apart"],
                         ["predeterminados", "preestabelecido", "pré-operatória"])


if __name__ == "__main__":
    unittest.main()
