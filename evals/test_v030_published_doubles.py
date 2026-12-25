"""v0.30: a word written twice that belongs to the text is not deleted; a slip still is."""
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


if __name__ == "__main__":
    unittest.main()
