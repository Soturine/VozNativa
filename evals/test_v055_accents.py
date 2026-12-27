"""v0.55: the accents an academic text gets wrong and the diagnosis did not see.

Every sentence here is invented. The right uses beside the wrong ones are of kinds seen in published text: an hour, an ordinal, a
name, "à toda", "devemo-lo", "ama-lo-á".
"""
import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread

NO_CRASE = {
    "O forno foi aquecido à 200 graus.": "aquecido a 200",
    "A massa descansou à 4ºC por dois dias.": "descansou a 4ºC",
    "O rendimento foi superior à 30 kg por saca.": "superior a 30",
    "A perda caiu à 8,33% no inverno.": "caiu a 8,33%",
    "O reparo foi destinado à essas famílias.": "destinado a essas",
    "Houve atenção à esta oficina.": "atenção a esta",
    "O aviso vale à cada morador.": "vale a cada",
    "A carta foi entregue à ela ontem.": "entregue a ela",
    "O valor se refere à toda a feira.": "refere a toda",
    "O prêmio vai à quem chegar primeiro.": "vai a quem",
    "A carga foi levada à um depósito.": "levada a um",
    "A peça foi enviada à uma oficina do bairro.": "enviada a uma",
    "As telhas à serem trocadas estão no pátio.": "telhas a serem",
}
CORRECT = (
    "A sessão começou à 1h da madrugada.", "O sino tocou à 1 hora em ponto.", "O prazo termina à 0h de sexta.",
    "O caso foi levado à 12ª Vara.", "O time subiu à 7ª posição.", "A oficina vendeu a prensa à 3M.",
    "Saiu à uma da tarde.", "O trem chegou à uma hora da manhã.", "Fechou à uma e meia.", "O carro saiu à toda.",
    "A feira abre às 10 horas.", "A verba foi repassada às 95 oficinas.", "Abre das 7 às 18 horas.",
    "Refiro-me à mesma oficina.", "Entregou a chave à outra moradora.", "Entregou a peça às nove oficinas.",
    "Ela entregou o molde à Dines.", "Obedeceu à mais velha.", "A peça é igual à das outras lojas.",
    "O pedido foi levado à síndica.", "Falou a essas famílias e a uma vizinha.", "O estudo associou a febre à sífilis.",
)


def found(text, kind=None):
    return [d for d in diagnose(text)["diagnostics"] if kind in (None, d["type"])]


def put_right(text):
    """The text with the form each finding offers."""
    for d in sorted((d for d in found(text) if d.get("fix")), key=lambda d: -d["start"]):
        text = text[:d["start"]] + d["fix"] + text[d["end"]:]
    return text


class NoCraseBefore(unittest.TestCase):
    def test_defect_it_is_found_and_put_right(self):
        for text, right in NO_CRASE.items():
            with self.subTest(text):
                self.assertEqual(["crase"], [d["type"] for d in found(text)])
                self.assertIn(right, put_right(text))

    def test_one_slip_is_said_once(self):
        """"qualquer" ends like an infinitive, so the older crase rule sees it as well."""
        for text in ("Ele se opõe à qualquer medida.", "O aviso vale à qualquer hora do dia."):
            with self.subTest(text):
                self.assertEqual(1, len(found(text, "crase")))

    def test_correct_uses_are_left_alone(self):
        for text in CORRECT:
            with self.subTest(text):
                self.assertEqual([], found(text, "crase"))

    def test_a_plural_is_a_question_because_there_are_two_ways_out(self):
        for text in ("O galpão foi cedido à moradores do bairro.", "O dano se deve à pressões do vento."):
            d, = found(text, "crase")
            self.assertEqual("suggest", d["action"], text)
            self.assertEqual(text, put_right(text))

    def test_a_quotation_is_not_corrected(self):
        text = 'Ela disse: "entreguei à essas moças o que era delas e fui embora".'
        self.assertEqual(text, proofread(text, diagnose(text), "PROOFREAD")["text"])


class TheCorrectionPassesItsOwnGate(unittest.TestCase):
    def test_uma_after_a_wrong_accent_is_not_an_hour(self):
        for text in (*NO_CRASE, "O conserto levou à uma nova oficina.", "O aviso se refere à uma peça e a duas rodas."):
            mended = put_right(text)
            self.assertNotEqual(text, mended)
            self.assertNotEqual("fail", compare(text, mended)["status"], text)

    def test_the_hour_is_still_a_number(self):
        for a, b in (("Saiu à uma da tarde.", "Saiu às duas da tarde."), ("A feira abre à uma.", "A feira abre às três."),
                     ("A oficina fecha à uma e meia.", "A oficina fecha às quatro e meia."), ("Chegou à uma com fome.", "Chegou às cinco com fome.")):
            self.assertEqual("fail", compare(a, b)["status"], a)


class AccentBeforeThePronoun(unittest.TestCase):
    def test_defect_the_infinitive_lost_its_accent(self):
        for text, right in (("É preciso compra-la antes da feira.", "comprá-la"), ("Eles vão estoca-los no galpão.", "estocá-los"),
                            ("Foi difícil faze-lo caber.", "fazê-lo"), ("Convém mante-las secas.", "mantê-las")):
            d, = found(text)
            self.assertEqual("infinitive_accent", d["type"])
            self.assertIn(right, put_right(text))

    def test_other_forms_need_no_accent(self):
        for text in ("Devemo-lo à paciência dela.", "Deixemo-la em paz.", "Vimo-lo ontem.", "Ela vai abri-lo amanhã.", "Ama-lo-á um dia.",
                     "Comprá-la foi fácil.", "Vão fazê-lo hoje.", "Há de punha-lo-ia dizer.", "É bom pô-lo no lugar.", "Tu ama-la e não dizes."):
            self.assertEqual([], found(text, "infinitive_accent"), text)

    def test_old_spelling_only_gets_a_suggestion(self):
        text = "Hontem quiz a senhora faze-lo ahi, na pharmacia do Sr. Annibal."
        self.assertTrue(all(d["action"] != "auto_fix" for d in found(text)))


class SeenInOpenText(unittest.TestCase):
    """What the reading of wiki pages showed before the conference, with other sentences."""

    def test_time_gone_by_asks_for_another_word(self):
        for text in ("O galpão foi erguido à 30 anos.", "O rio secou à 200 mil anos atrás.", "A oficina fechou à anos."):
            d, = found(text)
            self.assertEqual(("crase", "suggest", None), (d["type"], d["action"], d.get("fix")), text)
            self.assertIn("há", d["message"])

    def test_a_street_named_after_a_date_is_not_a_date(self):
        self.assertEqual([], found("Ela foi à 25 de Março comprar linha."))
        self.assertIn("de 7 a 14 de maio", put_right(t := "A feira vai de 7 à 14 de maio."))

    def test_the_page_left_out_after_a_page(self):
        self.assertEqual([], found("O molde está explicado da página 12 à 19 do caderno."))
        self.assertEqual(["crase"], [d["type"] for d in found("O molde está nas páginas 12 à 19 do caderno.")])

    def test_names_syllables_and_french_are_left_alone(self):
        for text in ("Nasceu em Castilla-La Mancha e mora no Recife.", "A palavra se separa assim: ca-va-lo.",
                     "Il est mort à 87 ans dans la ville.", "O balé tem um passo à trois."):
            self.assertEqual([], found(text), text)

    def test_an_order_is_not_an_infinitive(self):
        d, = found("Se achar defeitos, por favor, reporte-los ao mestre.")
        self.assertEqual(("infinitive_accent", "suggest", None), (d["type"], d["action"], d.get("fix")))


class OnlySuggested(unittest.TestCase):
    """Two conferences, 11 and 5 wrong of 150, against a limit of 2%: the right form is offered and the text stays as it is."""

    def test_nothing_new_is_corrected_without_the_person(self):
        for text in (*NO_CRASE, "É preciso compra-la antes da feira."):
            self.assertEqual({"suggest"}, {d["action"] for d in found(text)}, text)
            self.assertEqual(text, proofread(text, diagnose(text), "PROOFREAD")["text"])

    def test_defect_seen_in_the_second_conference(self):
        self.assertEqual([], found("O barco subiu da categoria 2.5 à 2.3 no outono."))
        self.assertIn("há", found("Só à uma coisa a fazer: esperar.")[0]["message"])


class SeenInTheFirstConference(unittest.TestCase):
    """The first conference failed: 11 of 150 automatic corrections were wrong. Same causes, other sentences."""

    def test_a_number_may_stand_for_a_feminine_noun(self):
        for text in ("O clube subiu à 2. Divisão no ano seguinte.", "O bairro pertence à 14a. Zona.", "O caso foi levado à 3a feira do mês.", "São 45 bairros ligados à 2a. zona e 599 à 15a. zona.",
                     "O texto não obedece à 4º regra."):
            self.assertEqual([], found(text, "crase"), text)
        for text in ("A oficina chegou à linha 19 e à 31 no mesmo mês.", "O programa roda em versões anteriores à 5.5."):
            self.assertEqual(["suggest"], [d["action"] for d in found(text, "crase")], text)

    def test_ranges_units_and_years_are_still_put_right(self):
        for text, right in (("O forno funcionou de 1912 à 1916.", "de 1912 a 1916"), ("A feira vai de 22 de março à 11 de maio.", "março a 11 de maio"),
                            ("A vila fica à 95 km do porto.", "a 95 km"), ("A tiragem foi limitada à 300 cópias.", "a 300 cópias"),
                            ("As peças são anteriores à 2013.", "a 2013"), ("O ângulo é igual à 55°.", "a 55°")):
            self.assertIn(right, put_right(text))

    def test_one_month_ago_asks_for_another_word(self):
        for text in ("Comprei o torno à um mês atrás.", "Uso esta bancada à um bom tempo.", "O forno desligou à 30 segundos."):
            d, = found(text, "crase")
            self.assertEqual(("suggest", None), (d["action"], d.get("fix")), text)

    def test_each_time_more_keeps_its_plural_article(self):
        self.assertEqual([], found("O atraso se deve às cada vez mais longas filas do porto.", "crase"))

    def test_what_someone_does_is_not_an_infinitive(self):
        for text in ("O ladrão prende o ferreiro no porão e maltrata-lo todo dia.", "O remédio é forte, Bruno toma-la e dorme.",
                     "O mestre encontra a mulher na oficina e chama-la para o almoço.", "Mas Rui a ignora-la o tempo todo."):
            self.assertEqual([None], [d.get("fix") for d in found(text, "infinitive_accent")], text)

    def test_what_asks_for_an_infinitive_still_puts_it_right(self):
        for text in ("Quero apagar a conta e apaga-la de vez.", "Não consegui mais encontra-la.", "Teve que apaga-la ontem.", "É melhor guarda-la na caixa.",
                     "Ela voltou a chama-lo ontem.", "Basta guarda-la.", "Prometeu olha-los com calma."):
            self.assertTrue(all(d.get("fix") for d in found(text, "infinitive_accent")) and found(text, "infinitive_accent"), text)

    def test_no_constant_of_the_module_is_defined_twice(self):
        import re
        from collections import Counter
        from pathlib import Path
        from voznativa import diagnose as module
        names = Counter(re.findall(r"^(_?[A-Za-z]\w*)\s*=", Path(module.__file__).read_text(encoding="utf-8"), re.M))
        self.assertEqual([], [n for n, k in names.items() if k > 1])    # the second one silently changes the rule that uses the first


class VerbAfterAPronoun(unittest.TestCase):
    def test_a_verb_is_not_told_to_take_a_plural(self):
        for text in ("A oficina os une na segunda.", "O ferreiro os prende na parede.", "A natureza as compõe em silêncio.",
                     "Nem sequer os tenho bem definidos."):
            self.assertEqual([], found(text, "plural_agreement"), text)

    def test_a_noun_without_its_plural_is_still_seen(self):
        for text in ("As garagem ficaram fechadas.", "Os dia de feira são longos.", "Todos os combate acabaram."):
            self.assertTrue(found(text, "plural_agreement"), text)


if __name__ == "__main__":
    unittest.main()
