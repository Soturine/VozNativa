"""v0.38: "plural determiner with a singular word" is named for a noun that lacks its plural, not for a pronoun before a verb, a subject,
"aos poucos", two ordinals that share a noun, nor for a word that makes no plural in -s."""
import json
import unittest
from pathlib import Path

import voznativa
from voznativa.diagnose import diagnose

VERB = ("A chuva começou e a guia os abriga na gruta.", "O treinador os coloca em campo cedo.", "A névoa às vezes os impede de sair.",
        "A dona recolhe as galinhas, e o cão as persegue.", "Pedro guardou as cartas; depois, as considero perdidas.",
        "Os avisou de manhã, antes da chuva.", "A escola abriu a porta para os visitarem no sábado.", "A tia pegou as malas e as ajuda a subir.",
        "O mestre tinha os chamado na véspera.", "Que nenhuma perda os abale.", "O guarda recolhe os botes e nunca os vende.")
SUBJECT = ("Uns pagam à vista, outros exigem prazo.", "Os barcos chegaram, e todos num estado ruim.", "O lago é por muitos visto como sagrado.",
           "O porto permite a outros copiar o modelo.", "Alguns saem cedo, alguns inclusive sem café.", "Estas contêm sal demais.",
           "O muro foi aos poucos coberto de hera.", "A vila cresce aos poucos enquanto a mata some.", "Uns ficam, e que outros dependa do tempo é natural.",
           "São questões certas acerca do preço.")
NO_PLURAL = ("A trilha passa pela terra dos sámi.", "O coro tinha os castrati na frente.", "Eles leram as villae do guia.",
             "Os kibutzim do norte votaram ontem.", "A praça recebeu os bahá'ís da cidade.", "O jornal citou os media locais.",
             "A equipe trocou os test matches de data.")
AGREES = ("O carro bateu entre as primeira e segunda curvas.", "Ela lançou seus quinto e sexto discos.", "A loja vende os limpa vidros.")
SLIP = ("Os menino correram na praça.", "Ele leu dois de seus livro na viagem.", "A prefeitura fechou as escola do bairro.",
        "Muitos turista visitam a serra.", "As cidade do litoral cresceram.", "O museu abriu nas década de 1970 e 1980.",
        "O time fez vários gol no jogo.", "Os sistema do prédio falharam.", "Os artista chegaram cedo.", "Os primeiro planos falharam.",
        "O texto cita os problema da rede.", "Eles pintaram as porta de um galpão.", "Os prisma de vidro quebraram.",
        "A lei mudou para os município do norte.", "Todos os clube votaram.", "Outros lugar ficaram vazios.", "As direcção mudou de sala.",
        "Os ataque pararam de madrugada.", "Fique com as conta arrumadas.", "Dormiram com as porta fechadas.", "Os papéi sumiram da mesa.",
        "Os hotéi da praia lotaram.", "Eles limparam as cangalha do burro.", "Chegaram os communista da capital.", "Os lábio secaram no frio.",
        "A sala guarda seus vídeo antigos.", "Os maioria dos sócios faltou.", "O chá leva muitas das antocianina da uva.",
        "Os museu da vila reabriram.", "Os táxi pararam na praça.", "Alguns item sumiram da lista.")


def _named(text, context=None):
    return [d for d in diagnose(text, context)["diagnostics"] if d["type"] in ("plural_agreement", "same_plural")]          # v0.92: with the form, the slip is a "same_plural"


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
                self.assertEqual([d["class"] for d in _named(text, {"register": {"value": "academic", "source": "explicit"}})], ["possible_contextual_error"])           # v0.71: a note in every register

    def test_the_gender_of_the_determiner_counts(self):
        """"As ajudas" is a noun in use and "os ajudas" is not: the same word is a slip after one and a verb after the other."""
        self.assertEqual(len(_named("A vila recebeu muitas ajuda do estado.")), 1)
        self.assertEqual(len(_named("As ajuda do estado chegaram.")), 1)
        self.assertEqual(_named("O vizinho chega cedo, e a filha os ajuda."), [])

    def test_the_counted_words_are_there_and_say_where_they_come_from(self):
        data = json.loads((Path(voznativa.__file__).parent / "data" / "plurals_pt_br.json").read_text(encoding="utf-8"))
        self.assertIn("20261201", data["source"])
        for gender, word in (("masculine", "papeis"), ("feminine", "contas"), ("verbs", "abale")):
            self.assertIn(word, data[gender].split())


if __name__ == "__main__":
    unittest.main()
