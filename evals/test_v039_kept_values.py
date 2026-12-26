"""v0.39 C9: a value that is still in the text is not a proven loss (docs/releases/v0.39/PLAN_FAITHFUL.md)."""
import pytest

from voznativa.compare import compare
from voznativa.spans import extract


def alerts(a, b, *severities):
    return [(i["code"], i.get("text") or i.get("label"), i.get("rewording")) for i in compare(a, b)["issues"]
            if i["severity"] in severities]


SAME_WRITING = [
    ("A feira abriu em 1 de abril de 2012 no galpão.", "A feira abriu em 1º de abril de 2012 no galpão."),
    ("O barco ficou em 3° lugar na regata.", "O barco ficou em 3.º lugar na regata."),
    ("O balão subiu a 12 500 metros naquela tarde.", "O balão subiu a 12.500 metros naquela tarde."),
    ("O cinema fechou no início dos anos 80 na vila.", "O cinema fechou no início dos anos 1980 na vila."),
    ("O cinema fechou na década de 80 na vila.", "O cinema fechou nos anos 1980 na vila."),
    ("O ônibus sai às 5:45h da praça.", "O ônibus sai às 5h45 da praça."),
    ("A mostra vai de 3 de agosto a 4 de agosto na praça.", "A mostra vai de 3 a 4 de agosto na praça."),
    ("Choveu em 3 de agosto e 4 de agosto de 2015 na serra.", "Choveu em 3 e 4 de agosto de 2015 na serra."),
    ("O moinho parou no início de janeiro 1946, sem peças.", "O moinho parou no início de janeiro de 1946, sem peças."),
    ("O time da serra venceu por 5-4 em casa.", "O time da serra venceu por 5 a 4 em casa."),
    ("A índice ficou em 0.124 no teste.", "A índice ficou em 0,124 no teste."),
    ("O clube jogou a temporada de 2017–18 na serra.", "O clube jogou a temporada de 2017–2018 na serra."),
    ("A obra durou de 1891–2 na vila.", "A obra durou de 1891–92 na vila."),
    ("A banda toca o som dos anos 40 aos 60 na praça.", "A banda toca o som dos anos 1940 a 1960 na praça."),
    ("O grupo cantou em \"Barco Azul.\" Depois saiu.", "O grupo cantou em \"Barco Azul\". Depois saiu."),
    ("A comuna tem 1 mercado e 13 vilas.", "A comuna tem um mercado e 13 vilas."),
    ("O grupo tocou \"Barco Azul\" no palco.", "O grupo tocou 'Barco Azul' no palco."),
]


@pytest.mark.parametrize("a,b", SAME_WRITING)
def test_the_same_value_in_another_writing_raises_nothing(a, b):
    for x, y in ((a, b), (b, a)):
        assert not [i for i in compare(x, y)["issues"] if i["code"] in ("span_missing", "span_added") and i["severity"] != "info"]


CHANGED = [
    ("A feira abriu em 1 de abril de 2012 no galpão.", "A feira abriu em 2 de abril de 2012 no galpão."),
    ("O barco ficou em 3.º lugar na regata.", "O barco ficou em 4.º lugar na regata."),
    ("O balão subiu a 12 500 metros naquela tarde.", "O balão subiu a 12 600 metros naquela tarde."),
    ("O cinema fechou no início dos anos 80 na vila.", "O cinema fechou no início dos anos 1970 na vila."),
    ("O cinema fechou nos anos 20 na vila.", "O cinema fechou nos anos 2020 na vila."),
    ("O ônibus sai às 5:45h da praça.", "O ônibus sai às 6h45 da praça."),
    ("A mostra vai de 3 a 4 de agosto na praça.", "A mostra vai de 2 a 4 de agosto na praça."),
    ("A mostra vai de 3 a 4 de agosto na praça.", "A mostra vai de 3 de julho a 4 de agosto na praça."),
    ("O time da serra venceu por 5-4 em casa.", "O time da serra venceu por 5-3 em casa."),
    ("O clube jogou a temporada de 2017–18 na serra.", "O clube jogou a temporada de 2017–19 na serra."),
    ("A banda toca o som dos anos 40 aos 60 na praça.", "A banda toca o som dos anos 40 aos 50 na praça."),
    ("A 1.ª etapa saiu da vila.", "A segunda etapa saiu da vila."),
    ("O índice ficou em 0.124 no teste.", "O índice ficou em 124 no teste."),
    ("Foram 17 casos no porto.", "Foram 18 casos no porto."),
    ("A oficina fica em Recife há anos.", "A oficina fica em Natal há anos."),
    ("Paula assinou o termo com o Mário.", "Paula assinou o termo com a Mária."),
    ("O grupo tocou \"Barco Azul\" no palco.", "O grupo tocou 'Barco Verde' no palco."),
    ("Foram 17 casos em 1998 e 17 casos em 2001.", "Foram 17 casos em 1998 e 19 casos em 2001."),
]


@pytest.mark.parametrize("a,b", CHANGED)
def test_another_value_is_still_refused_or_asked(a, b):
    for x, y in ((a, b), (b, a)):
        assert compare(x, y)["status"] in ("fail", "review_required")
    if "Mário" not in a:
        assert compare(a, b)["status"] == "fail"


ASKED = [
    ("Nasceu em 1896 na serra. Mudou-se da serra em 1896.", "Nasceu em 1896 na serra, de onde logo se mudou.", "fewer_mentions"),
    ("A eleição de 2004 ocorreu em 3 de outubro de 2004.", "A eleição ocorreu em 3 de outubro de 2004.", "inside_another_value"),
    ("O raio mede 42.233 metros no mapa.", "O raio mede 42,233 metros no mapa.", "decimal_mark"),
    ("A 1.ª etapa saiu da vila.", "A primeira etapa saiu da vila.", "ordinal_in_words"),
    ("Abriu em julho de 2012 e fechou em novembro de 2012.", "Abriu em julho de 2012 e fechou em novembro do mesmo ano.", "date_in_parts"),
    ("Foi eleito em 1976. Em maio do ano seguinte saiu.", "Foi eleito em 1976. Em maio de 1977 saiu.", "date_in_parts"),
    ("Ana e Rui abriram a loja e depois saíram.", "Ana e Rui abriram a loja e depois os dois saíram.", "definite_count"),
    ("A estreia foi adiada duas vezes no inverno.", "A estreia teve dois adiamentos no inverno.", "times_counted_otherwise"),
    ("Pilotou o \"Falcão H-10\" na feira.", "Pilotou o Falcão H-10 na feira.", "quote_marks_removed"),
    ("Ipiranga é uma vila do Peru perto do rio.", "Ipiranga é uma vila peruana perto do rio.", "name_as_adjective"),
    ("A costa da Venezuela é longa.", "A costa venezuelana é longa.", "name_as_adjective"),
    ("A vila fica no Jura Bernense hoje.", "A vila fica no Jura Bernês hoje.", "name_as_adjective"),
    ("O Comitê Holandês vetou a obra.", "O Comitê da Holanda vetou a obra.", "name_as_adjective"),
    ("Foi à antiga República Socialista do vale.", "Foi às antigas repúblicas socialistas do vale.", "spelling_variant"),
    ("Venceu como Melhor Actor na feira.", "Venceu como Melhor Ator na feira.", "spelling_variant"),
    ("Estuda na Thammasat University desde maio.", "Estuda na Universidade Thammasat desde maio.", "spelling_variant"),
    ("A loja usa «rodinhas» de apoio na feira.", "A loja usa rodinhas de apoio na feira.", "quote_marks_removed"),
    ("O barco saiu de Nova Iorque cedo.", "O barco saiu de Nova York cedo.", "spelling_variant"),
    ("A escola das Forças Navais abriu cedo.", "A escola da Força Naval abriu cedo.", "spelling_variant"),
    ("As vespas da Irlanda ficaram no museu.", "As vespas irlandesas ficaram no museu.", "name_as_adjective"),
    ("A sede fica na República Oriental do Uruguai desde maio.", "A sede fica no Uruguai desde maio.", "name_shortened"),
    ("A ponte hoje é um mirante do bairro.", "A ponte atualmente é um mirante do bairro.", "today_or_currently"),
    ("Votou contra nas duas ocasiões do ano.", "Votou contra em ambas as ocasiões do ano.", "both"),
    ("O filme foi visto dentro de uma semana após a estreia.", "O filme foi visto na semana seguinte à estreia.", "one_or_article"),
]


@pytest.mark.parametrize("a,b,why", ASKED)
def test_a_value_still_in_the_text_is_a_question(a, b, why):
    assert compare(a, b)["status"] == "review_required"
    assert why in [r for _, _, r in alerts(a, b, "major")]


NOT_KEPT = [
    ("A sede fica na Universidade de São Paulo desde maio.", "A sede fica na Universidade de Campinas desde maio."),
    ("O barco saiu de Nova Iorque cedo.", "O barco saiu de Nova Lima cedo."),
    ("O curso de Mariana Prado abriu cedo.", "O curso de Marina Prado abriu cedo."),
    ("A sede fica em Mato Grosso do Sul desde maio.", "A sede fica em Mato Grosso do Oeste desde maio."),
    ("As obras de Fevereiro e Março atrasaram.", "As obras de Março e Março atrasaram."),
    ("O curso de Rui Silva abriu cedo.", "O curso de Rui Silveira abriu cedo."),
    ("Rui abriu a loja no inverno.", "Rui abriu duas lojas no inverno."),
    ("Fechou em novembro de 2012 na vila.", "Fechou em novembro na vila."),
    ("O laudo prova que houve falha.", "O laudo mostra que houve falha."),
    ("As vespas da Irlanda ficaram no museu.", "As vespas ficaram no museu."),
    ("A ponte hoje é um mirante do bairro.", "A ponte é um mirante do bairro."),
    ("Ela disse: \"o galpão vai abrir na semana seguinte ao desfile\".", "Ela disse que o galpão abre depois do desfile."),
]


@pytest.mark.parametrize("a,b", NOT_KEPT)
def test_a_value_that_is_gone_is_still_refused(a, b):
    assert compare(a, b)["status"] == "fail"


@pytest.mark.parametrize("text", ["Serviu na Segunda Guerra Mundial.", "Terminou na sexta posição.", "Foi a escolha na segunda rodada.",
                                  "Caiu para a Segunda Divisão."])
def test_an_ordinal_is_not_a_day_of_the_week(text):
    assert "weekday" not in [s.type for s in extract(text)]


@pytest.mark.parametrize("text", ["A reunião é na sexta.", "Volta na segunda de manhã.", "Na sexta chegou o barco.", "Fica para a quinta às 10h.",
                                  "Na segunda Ana viajou.", "Na segunda começa a obra."])
def test_a_day_of_the_week_is_still_one(text):
    assert "weekday" in [s.type for s in extract(text)]


def test_a_second_thing_is_not_a_duration():
    assert [s.type for s in extract("Houve um segundo turno na vila.")] == []
    assert [s.key for s in extract("Parou por um segundo e voltou.")] == ["quantity:1:s"]


SAID_ANOTHER_WAY = [
    ("O guarda é incapaz de abrir o portão.", "O guarda não consegue abrir o portão."),
    ("Os guardas estavam impotentes para deter a enchente.", "Os guardas não conseguiram deter a enchente."),
    ("Desafiou sem sucesso o campeão do bairro.", "Fracassou ao desafiar o campeão do bairro."),
    ("A ponte caiu devido à enchente de maio.", "A ponte caiu pela enchente de maio."),
    ("Estudos demonstram que a horta reduz o lixo.", "Estudos mostram que a horta reduz o lixo."),
    ("A chuva é gerada pelo encontro de dois ventos.", "A chuva resulta do encontro de dois ventos."),
    ("Espera-se que seis barcos cheguem ao cais.", "Seis barcos devem chegar ao cais."),
    ("Venceu a prova dos 100 metros no domingo.", "Venceu os 100 metros no domingo."),
    ("As garças são frequentemente vistas no lago.", "As garças costumam ser vistas no lago."),
]


@pytest.mark.parametrize("a,b", SAID_ANOTHER_WAY)
def test_a_marker_said_another_way_is_a_question(a, b):
    assert compare(a, b)["status"] == "review_required"


CLAIM_CHANGED = [
    ("O guarda consegue abrir o portão.", "O guarda não consegue abrir o portão."),
    ("A ponte caiu devido à enchente de maio.", "A ponte caiu depois da enchente de maio."),
    ("Estudos demonstram que a horta reduz o lixo.", "Estudos sugerem que a horta reduz o lixo."),
    ("Desafiou com sucesso o campeão do bairro.", "Desafiou sem sucesso o campeão do bairro."),
    ("Há prova de que o portão abriu cedo.", "Há relato de que o portão abriu cedo."),
    ("A ponte caiu devido à chuva. O muro caiu devido ao vento.", "A ponte caiu pela chuva. O muro caiu depois do vento."),
    ("A obra pode atrasar neste mês.", "A obra vai atrasar neste mês."),
]


@pytest.mark.parametrize("a,b", CLAIM_CHANGED)
def test_a_changed_claim_is_still_refused(a, b):
    assert compare(a, b)["status"] == "fail"


@pytest.mark.parametrize("text,keys", [
    ("Em 2019, mil pessoas vieram.", ["number:2019", "number:1000"]),
    ("A data é 1531. Milhões de fiéis visitam o local.", ["number:1531", "number:1000000"]),
    ("Eram dois. Mil pessoas viram.", ["number:2", "number:1000"]),
    ("Foram 5 milhões de sacas.", ["number:5000000"]),
    ("Foram dois\nmil sacos.", ["number:2000"]),
])
def test_a_scale_belongs_only_to_the_number_beside_it(text, keys):
    """"Em 2019, mil pessoas" read no "mil": swapping it passed in silence."""
    assert [s.key for s in extract(text)] == keys


def test_a_number_after_a_year_and_a_comma_is_compared():
    assert compare("Em 2019, mil pessoas vieram ao cais.", "Em 2019, milhões de pessoas vieram ao cais.")["status"] == "fail"
