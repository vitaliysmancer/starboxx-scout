import pytest

from app.schema import get_fields, load_schema
from app.validation import validate_value


@pytest.fixture(scope="module")
def fields():
    return get_fields(load_schema())


def test_schema_laedt(fields):
    assert len(fields) == 25
    assert "geburtsdatum" in fields


def test_geburtsdatum(fields):
    f = fields["geburtsdatum"]
    assert validate_value(f, "15.03.1990") is None
    assert validate_value(f, "15.03.2090") is not None
    assert validate_value(f, "1990-03-15") is not None
    assert validate_value(f, "01.01.1800") is not None


def test_koerpergroesse(fields):
    f = fields["koerpergroesse"]
    assert validate_value(f, 170) is None
    assert validate_value(f, 29) is not None
    assert validate_value(f, 251) is not None
    assert validate_value(f, True) == "Bitte eine Zahl angeben."


def test_haarfarbe(fields):
    f = fields["haarfarbe"]
    assert validate_value(f, "2") is None
    assert validate_value(f, "999") is not None
    assert validate_value(f, 2) is not None  # Zahl statt Text


def test_aussehen_typ_liste(fields):
    f = fields["aussehen_typ"]
    assert validate_value(f, ["afro"]) is None
    assert validate_value(f, "afro") is not None  # Text statt Liste
    assert validate_value(f, ["afro", "xyz"]) is not None