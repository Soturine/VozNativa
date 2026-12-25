"""v0.33: a plural "fazer" or "haver" that is right is not put in the singular; a slip still is; next to old spelling
"haver" is suggested, never fixed."""
import unittest

from voznativa.diagnose import diagnose, proofread

FORMAL = {"register": {"value": "academic", "source": "explicit"}}
RULES = ("impersonal_fazer", "existential_haver")
RIGHT = {
    "silence": "Os jogadores fizeram um minuto de silêncio antes do apito inicial.",
    "birthday": "As irmãs fazem 40 anos no próximo sábado.",
    "birthday, relative": "O padeiro tem dois netos, que farão 15 anos em maio.",
    "birthday, when": "Quando fizeram 18 anos, os primos abriram uma oficina.",
    "career": "Os cantores fizeram trinta anos de carreira no mês passado.",
    "work": "O jornal diz que fizeram dois anos de testes com o motor.",
    "the same as before": "O bairro repetiu o que os vizinhos fizeram três meses antes.",
    "with a pronoun": "Eles fizeram dois anos que valeram por dez.",
    "wish": "Bem hajam os médicos daquele hospital.",
    "wish, against": "Mal hajam quantos mentem por dinheiro.",
    "auxiliary, accent": "Podem concorrer os alunos que hajam concluído o curso.",
    "auxiliary, adverb": "O juiz ouvirá as partes que hajam formalmente recusado o acordo.",
    "auxiliary, subject between": "Não creio que hajam os pedreiros terminado a obra.",
    "auxiliary, compound of vir": "O relatório cita os técnicos que hajam intervindo na obra.",
    "auxiliary after a quantity": "Haviam alguns guardas caído da ponte durante a noite.",
    "to get, singular object": "Os pescadores houveram licença do rei para sair ao mar.",
    "to get, article": "Depois de dois dias os soldados houveram a vitória.",
    "to have, contract": "As empresas que do município hajam subsídio prestarão contas.",
    "to have to": "Os condes houveram de partir antes do inverno.",
    "to have to, subject between": "Mandou que hajam os ditos mestres seus ajudantes de pagar a multa.",
    "auxiliary, pronoun": "Os teus netos haverão te agradecer um dia.",
}
WRONG = {
    "that": ("Fazem dois anos que a ponte caiu.", "Faz dois anos"),
    "that, mid-sentence": ("O prefeito lembrou que faziam dez anos que a escola esperava reforma.", "fazia dez anos"),
    "and a half": ("Fazem três anos e meio que o museu fechou.", "Faz três anos"),
    "since": ("Fazem duas semanas desde a última chuva.", "Faz duas semanas"),
    "whole sentence": ("Quando foi o acidente? Fazem seis meses.", "Faz seis meses"),
    "exist": ("Houveram atrasos na entrega das chaves.", "Houve atrasos"),
    "exist, devido": ("Não houveram aulas devido à greve.", "houve aulas"),
    "exist, quantity": ("Haviam muitos carros no mercado.", "Havia muitos"),
    "exist, future": ("Haverão novas provas em agosto.", "Haverá novas"),
    "exist, group": ("Houveram uma série de protestos na capital.", "Houve uma série"),
    "exist, about": ("Houveram cerca de vinte feridos.", "Houve cerca de vinte"),
    "exist, none": ("Não houveram nenhum problema na entrega.", "houve nenhum"),
    "exist, small number": ("Haviam cinco pessoas no carro.", "Havia cinco"),
    "exist, with 'que' after": ("Houveram discussões que duraram dias.", "Houve discussões"),
    "exist, article": ("Houveram as reuniões de sempre na sede.", "Houve as reuniões"),
}

OLD = ("Contaram ao capitão tudo o que elles houveram dos moradores.", "Não haverão penas os réos que pagarem a divida.",
       "Pela manhã houveram grandes chuvas n'aquella villa.", "Os que hum dia houveram terras no valle as perderam.",
       "Naquelle tempo haviam muitos theatros na cidade.", "Os bispos, aos quaes haverão contas de pedir, calaram-se.",
       "Diz o assumpto da carta que houveram delles cinco navios.", "Naõ sey ſe houveram novas da frota.")
CURRENT = ("Houveram falhas no smartphone e no software.", "Houveram protestos em Belleville, segundo William Bonner.",
           "Houveram convicções, infecções e confecções no relatório.", "A oposição disse connosco que houveram desvios.",
           "Houveram mães, pães e reações ao comentário.", "Houveram ilhas que a maré cobriu.")


def _found(text, context=FORMAL):
    return [d for d in diagnose(text, context)["diagnostics"] if d["type"] in RULES]


class ImpersonalVerbs(unittest.TestCase):
    def test_a_plural_that_is_right_is_left_alone(self):
        for name, text in RIGHT.items():
            for context in (FORMAL, None):
                with self.subTest(name, declared=bool(context)):
                    self.assertEqual(_found(text, context), [])

    def test_a_slip_is_still_fixed(self):
        for name, (text, fixed) in WRONG.items():
            with self.subTest(name):
                self.assertIn(fixed, proofread(text, diagnose(text, FORMAL), "PROOFREAD")["text"])

    def test_an_open_case_is_suggested_and_says_why(self):
        for text in ("Naquele tempo já faziam vinte anos.", "Em maio fazem dez anos da enchente.", "Fazem dois anos de sua morte."):
            with self.subTest(text):
                found = _found(text)
                self.assertEqual([d["action"] for d in found], ["suggest"])
                self.assertIn("if somebody did it", found[0]["message"])

    def test_next_to_old_spelling_haver_is_suggested(self):
        for text in OLD:
            with self.subTest(text):
                found = _found(text)
                self.assertEqual([d["action"] for d in found], ["suggest"])
                self.assertIn("to get or to have", found[0]["message"])
                self.assertEqual(proofread(text, diagnose(text, FORMAL), "PROOFREAD")["text"], text)

    def test_current_words_are_not_old_spelling(self):
        for text in CURRENT:
            with self.subTest(text):
                self.assertEqual([d["action"] for d in _found(text)], ["auto_fix"])

    def test_an_old_quotation_far_away_changes_nothing(self):
        far = "Disse elle que hontem vira a janella aberta. " + "A escola abriu as portas de manhã. " * 60
        text = far + "Houveram atrasos na entrega das chaves."
        self.assertEqual([d["action"] for d in _found(text)], ["auto_fix"])


if __name__ == "__main__":
    unittest.main()
