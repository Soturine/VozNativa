"""v0.39: "Em 2019, mil pessoas vieram": the thousand after a year and a comma was not read, and swapping it passed in silence."""
import pytest

from voznativa.compare import compare
from voznativa.spans import extract


@pytest.mark.parametrize("text,keys", [
    ("Em 2019, mil pessoas vieram.", ["number:2019", "number:1000"]),
    ("A data é 1531. Milhões de fiéis visitam o local.", ["number:1531", "number:1000000"]),
    ("Eram dois. Mil pessoas viram.", ["number:2", "number:1000"]),
    ("Foram 5 milhões de sacas.", ["number:5000000"]),
    ("Foram dois\nmil sacos.", ["number:2000"]),
])
def test_a_scale_belongs_only_to_the_number_beside_it(text, keys):
    assert [s.key for s in extract(text)] == keys


def test_a_number_after_a_year_and_a_comma_is_compared():
    assert compare("Em 2019, mil pessoas vieram ao cais.", "Em 2019, milhões de pessoas vieram ao cais.")["status"] == "fail"
