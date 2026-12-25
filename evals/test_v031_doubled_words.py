"""v0.31: a word written twice that belongs to the text is not deleted; a slip still is."""
import unittest

from voznativa.diagnose import diagnose, proofread

KEPT = {
    "subspecies": "O besouro Cerambyx velutus velutus é uma subespécie descrita no século passado.",
    "subspecies, short": "No norte vive a Panthera leo leo, que perdeu quase toda a área original.",
    "subspecies, abbreviated genus": "As operárias de A. laevis laevis morreram antes das demais no ensaio.",
    "subspecies in a list": "Subespécies reconhecidas:\n\n* Morpho cypria cypria - descrita em 1851\n\n* Morpho cypria alba",
    "piece of a name": "A irmã mais nova, Sun Lue'e e o mestre estavam sentados na sala.",
    "piece of an abbreviation": "Tenho o gosto de mostrar a V. Ex.a a minha estima por esta casa.",
    "non-breaking hyphen": "Abriu a carta e entregou\u2011a a Pedro, que esperava na porta.",
    "soft hyphen before": "O bispo tinha me\u00addo do governo e do inverno daquela serra.",
    "soft hyphen after": "O barco virou e a tripulação ficou na na\u00adtureza bruta por dias.",
    "item with a bracket": "As competências das alíneas b), d) e e) do artigo anterior são da câmara.",
    "item after a letter": "Vale o disposto nas alíneas c, d e e do inciso segundo da lei.",
    "item before a letter": "De particular interesse são os planetas e e f, os mais frios do grupo.",
    "cada um um": "Distribuiu a cada um um pedaço de pão e foi embora.",
    "cada uma uma": "As irmãs seguravam cada uma uma taça de vinho.",
    "ordinal and noun": "Ele marcou nove pontos no quarto quarto e virou a partida.",
    "idiom": "A casa é assim assim, nem boa nem ruim, mas serve.",
    "loan": "O prato do dia era shabu shabu, com carne fina e legumes.",
    "letter that Portuguese borrows": "O cheiro de wemba wemba vinha da cozinha dos fundos.",
    "syllables": "O velho cantava ra ra pela rua, sem ligar para ninguém.",
    "another alphabet": "A segunda faixa do disco se chama 두근 두근 e abre o lado B.",
    "that of": "A área do município é diferente da da capital, que cresceu para o norte.",
    "that of, measured": "A densidade da ilha é o dobro, quase dupla da da costa vizinha.",
    "that of, with an adverb": "O clima do vale difere bastante do do planalto, mais seco e mais frio.",
    "those of": "Os salários da fábrica foram fixados à imitação dos dos ferroviários.",
    "letters named as letters": "Na escola antiga ensinavam que as vogais e e o soam fechadas naquela sílaba.",
    "items named by letters": "São nulos os atos previstos nas alíneas a a c do artigo anterior.",
    "surname that starts with de": "O pintor Karel de Wulmer morreu cedo. A obra de de Wulmer ficou esquecida.",
    "number": "O grupo ficou três semanas no no. 1 da lista de mais vendidos.",
    "day by day": "O filme mostra o dia dia das enfermeiras de um hospital do interior.",
    "people who neither study nor work": "A pesquisa ouviu os nem nem de cinco capitais brasileiras.",
    "word that is not common Portuguese": "A dança se chama brulim brulim e nasceu no litoral.",
    "word alone between marks": "O garoto passou assobiando (casa casa) e virou a esquina.",
    "verse": "Vinha o vento da serra\n\nCom vento vento e luar\n\nVinha a moça da terra\n\nCom vontade de cantar",
    "old verse": "Fez Santa Maria gran ben\n\na a moller que en Burgos non ouve quen a guardasse.",
    "slash": "O curso deixa o/a aluno/a a uma distância segura da máquina.",
    "letter in brackets": "Na nova grafia o texto regist(r)a a mudança com precisão.",
    "letter written as an entity": "O programa n&atilde;o o deixou entrar na sala ontem.",
    "end of an address": "Mande a mensagem para contato@exemplo.com com o nome do curso.",
    "symbol before a full stop": "A energia do elétron é representada na fórmula por e e. O próton fica fora.",
    "interval": "Calcule a integral no intervalo de a a b e desenhe a curva.",
    "two columns": "Compare os comandos dos dois sistemas:\n\ndate\t   date   mostra a hora",
    "loan spelt with common letters": "A variável é do tipo long long e ocupa oito bytes.",
    "surname with an article": "O governo de de la Fuente enfrentou uma crise no primeiro ano.",
    "that of, after a percentage": "O peso do filhote é de 10% do do adulto da mesma espécie.",
    "that of, after as": "A língua da ilha difere tanto da língua do porto quanto da da serra.",
    "must": "O general tinha de de alguma forma frear o avanço da tropa.",
    "missing a": "O goleiro recebeu respiração boca boca ainda no gramado.",
    "name of a game": "As crianças brincavam de esconde esconde no quintal da escola.",
    "stops": "O ônibus para para um almoço rápido no meio da viagem.",
    "social class": "O bairro é de classe média média, com casas de dois andares.",
    "refrain": "Vem a noite e o sino chama chama na capela.\n\nDorme a vila e o sino chama chama outra vez.",
}
FIXED = {
    "article": "O prefeito abriu a a sessão às nove horas da manhã.",
    "preposition": "O relatório trata de de dois assuntos bem diferentes.",
    "conjunction": "O prefeito e e o secretário assinaram o contrato ontem.",
    "conjunction between sentences": "O time venceu o primeiro jogo e e perdeu os dois seguintes.",
    "one": "O diretor contratou um um consultor para o projeto.",
    "noun": "A empresa divulgou os dados dados do trimestre passado.",
    "after a name, with an accent": "Camila também também abriu os shows da turnê europeia.",
    "after a name, a verb": "O clube informou que Pedro ganhou ganhou o prêmio do ano.",
    "after an article in capital": "Os alunos alunos chegaram cedo para a prova final.",
    "function word more than once": "Falou de de futebol na praça.\n\nDepois falou de de política em casa.",
    "rare word with a Portuguese ending": "Os alunos do fundo ficaram cochichando cochichando durante a prova.",
    "of the": "O presidente da da República viajou ontem para o interior.",
    "of the, plural": "A lista dos dos candidatos saiu na segunda-feira.",
    "of before a name": "O congresso de de Lisboa reuniu quinhentas pessoas.",
    "day and number": "A sessão ficou para o dia dia 30 de março.",
    "in order to": "O prefeito viajou para para assinar o contrato com o banco.",
    "of before the name of a title": "Em 1720 ela casou com o Duque de de Borba, regente do reino.\n\nLuís de Borba morreu cedo.",
    "one, before a full stop": "Dos três candidatos, só restou um um. O segundo desistiu.",
    "beside a hyphen": "O pesquisador e e x-representante falou na abertura do encontro.",
    "after a full stop": "A reunião acabou. Em em seguida a diretora saiu.",
}


def _doubles(text):
    return [d for d in diagnose(text)["diagnostics"] if d["type"] == "repeated_word"]


class PublishedDoubles(unittest.TestCase):
    def test_a_double_that_belongs_to_the_text_stays(self):
        for name, text in KEPT.items():
            with self.subTest(name):
                self.assertEqual([d for d in _doubles(text) if d["action"] == "auto_fix"], [])
                self.assertEqual(proofread(text, diagnose(text), "PROOFREAD")["text"], text)

    def test_a_slip_is_still_fixed(self):
        for name, text in FIXED.items():
            with self.subTest(name):
                self.assertTrue(any(d["action"] == "auto_fix" for d in _doubles(text)))
                self.assertNotEqual(proofread(text, diagnose(text), "PROOFREAD")["text"], text)

    def test_a_possible_scientific_name_is_named_for_a_person_to_decide(self):
        found = _doubles(KEPT["subspecies"])
        self.assertEqual([d["action"] for d in found], ["suggest"])
        self.assertIn("scientific name", found[0]["message"])

    def test_the_word_list_is_in_the_package_and_in_order(self):
        from voznativa.doubled import common_words
        words = common_words()
        self.assertEqual(len(words), 20000)
        self.assertLess(words["de"], words["prefeito"])
        self.assertNotIn("velutus", words)


if __name__ == "__main__":
    unittest.main()
