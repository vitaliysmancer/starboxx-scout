import pytest

from app.dialog import is_applicable, ist_optional
from app.schema import get_fields, load_schema

GRUPPE = ("konfektion", "konfektionsgroesse", "schuhgroesse")


@pytest.fixture(scope="module")
def fields():
    return get_fields(load_schema())


def test_zwingend_bei_schauspieler(fields):
    antworten = {"taetigkeit": ["5"]}
    for name in GRUPPE:
        assert is_applicable(fields[name], antworten) is True
        assert ist_optional(fields[name], antworten) is False


def test_angebot_bei_influencer(fields):
    antworten = {"taetigkeit": ["17"]}
    for name in GRUPPE:
        assert is_applicable(fields[name], antworten) is True
        assert ist_optional(fields[name], antworten) is True


def test_nie_bei_synchronsprecher_und_publikum(fields):
    for auswahl in (["6"], ["18"], ["6", "18"]):
        antworten = {"taetigkeit": auswahl}
        for name in GRUPPE:
            assert is_applicable(fields[name], antworten) is False
            assert ist_optional(fields[name], antworten) is False


def test_zwingend_gewinnt_bei_gemischter_auswahl(fields):
    antworten = {"taetigkeit": ["17", "5"]}
    assert is_applicable(fields["konfektion"], antworten) is True
    assert ist_optional(fields["konfektion"], antworten) is False


def test_synchronsprecher_plus_zwingend(fields):
    antworten = {"taetigkeit": ["6", "5"]}
    assert is_applicable(fields["konfektion"], antworten) is True
    assert ist_optional(fields["konfektion"], antworten) is False


def test_ohne_taetigkeit_keine_frage(fields):
    for name in GRUPPE:
        assert is_applicable(fields[name], {}) is False
        assert ist_optional(fields[name], {}) is False


def test_brustumfang_kein_angebot(fields):
    antworten = {"taetigkeit": ["17"]}
    assert is_applicable(fields["brustumfang"], antworten) is False
    assert ist_optional(fields["brustumfang"], antworten) is False