"""v0.38: "plural determiner with a singular word" is named for a noun that lacks its plural, not for a pronoun before a verb, a subject,
"aos poucos", two ordinals that share a noun, nor for a word that makes no plural in -s."""
import unittest

from voznativa.diagnose import diagnose

VERB = ("A chuva começou e a guia os abriga na gruta.", "O treinador os coloca em campo cedo.", "A névoa às vezes os impede de sair.",
        "A dona recolhe as galinhas, e o cão as persegue.", "Pedro guardou as cartas; depois, as considero perdidas.",
        "Os avisou de manhã, antes da chuva.", "A escola abriu a porta para os visitarem no sábado.", "A tia pegou as malas e as ajuda a subir.",
        "O mestre tinha os chamado na véspera.")
SUBJECT = ("Uns pagam à vista, outros exigem prazo.", "Os barcos chegaram, e todos num estado ruim.", "O lago é por muitos visto como sagrado.",
           "O porto permite a outros copiar o modelo.", "Alguns saem cedo, alguns inclusive sem café.", "Estas contêm sal demais.",
           "O muro foi aos poucos coberto de hera.", "A vila cresce aos poucos enquanto a mata some.")
NO_PLURAL = ("A trilha passa pela terra dos sámi.", "O coro tinha os castrati na frente.", "Eles leram as villae do guia.",
             "Os óblast do norte votaram ontem.", "A praça recebeu os bahá'ís da cidade.", "O jornal citou os media locais.",
             "A equipe trocou os test matches de data.")
AGREES = ("O carro bateu entre as primeira e segunda curvas.", "Ela lançou seus quinto e sexto discos.", "A loja vende os limpa vidros.")
SLIP = ("Os menino correram na praça.", "Ele leu dois de seus livro na viagem.", "A prefeitura fechou as escola do bairro.",
        "Muitos turista visitam a serra.", "As cidade do litoral cresceram.", "O museu abriu nas década de 1970 e 1980.",
        "O time fez vários gol no jogo.", "Os sistema do prédio falharam.", "Os artista chegaram cedo.", "Os primeiro planos falharam.",
        "O texto cita os problema da rede.", "Eles pintaram as porta de um galpão.", "Os prisma de vidro quebraram.",
        "A lei mudou para os município do norte.", "Todos os clube votaram.", "Outros lugar ficaram vazios.", "As direcção mudou de sala.",
        "Os museu da vila reabriram.", "Os táxi pararam na praça.", "Alguns item sumiram da lista.")


def _named(text, context=None):
    return [d for d in diagnose(text, context)["diagnostics"] if d["type"] == "plural_agreement"]


class PluralAgreement(unittest.TestCase):
    def _silent(self, texts):
        for text in texts:
            with self.subTest(text):
                self.assertEqual(_named(text), [])

    def test_a_pronoun_before_a_verb(self):
        self._silent(VERB)

    def test_a_determiner_that_stands_alone(self):
        self._silent(SUBJECT)

    def test_a_word_with_no_plural_in_s(self):
        self._silent(NO_PLURAL)

    def test_what_already_agrees(self):
        self._silent(AGREES)

    def test_the_slip_is_still_named_and_only_suggested(self):
        for text in SLIP:
            with self.subTest(text):
                self.assertEqual([d["action"] for d in _named(text)], ["suggest"])
                self.assertEqual([d["class"] for d in _named(text, {"register": {"value": "academic", "source": "explicit"}})], ["formal_error"])


if __name__ == "__main__":
    unittest.main()
