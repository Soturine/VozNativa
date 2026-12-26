"""v0.39 (C8): asking for a referent by one of its forms ("macaxeira") read as "no evidence there"; it is a name the atlas does not have."""
from voznativa.atlas import suggest


def said(referent, place="Recife"):
    s = suggest(referent, place)
    assert s["status"] == "abstain" and s["form"] is None
    return s["reasons"]


def test_a_form_given_as_a_referent_is_sent_to_its_referents():
    first = said("macaxeira")[0]
    assert "is a form, not a referent" in first and "mandioca-mansa" in first


def test_a_name_the_atlas_does_not_have_is_not_reported_as_missing_evidence():
    reasons = said("xyz")
    assert "no referent called 'xyz'" in reasons[0] and "atlas coverage" in reasons[0]
    assert not any("E2+" in r for r in reasons)


def test_a_known_referent_keeps_the_old_answer():
    assert not any("called" in r or "is a form" in r for r in said("mandioca"))
    assert any("E2+" in r for r in said("mandioca"))
