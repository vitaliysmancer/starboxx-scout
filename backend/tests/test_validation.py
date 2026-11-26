import pytest

from app.schema import get_fields, load_schema
from app.validation import validate_value


@pytest.fixture(scope="module")
def fields():
    return get_fields(load_schema())


def test_schema_laedt(fields):
    assert len(fields) == 48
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


def test_email_ist_pflichtfeld_direkt_nach_telefonnummer(fields):
    f = fields["email"]
    assert f["type"] == "email"
    assert f["required"] is True
    namen = list(fields)
    assert namen.index("email") == namen.index("telefonnummer") + 1


@pytest.mark.parametrize(
    "adresse",
    [
        "max@example.de",
        "max.mustermann+scout@mail.example.com",
        "max_muster@uni-berlin.de",
        "  max@example.de  ",  # Leerzeichen am Rand werden später entfernt
    ],
)
def test_email_gueltig(fields, adresse):
    assert validate_value(fields["email"], adresse) is None


@pytest.mark.parametrize(
    "adresse",
    [
        "",
        "max",
        "max@",
        "@example.de",
        "max@example",
        "max@@example.de",
        "max@exa mple.de",
        "ma x@example.de",
        "max..m@example.de",
        ".max@example.de",
        "max.@example.de",
        "max@-example.de",
        "max@example-.de",
        "max@example.d",
        "a" * 250 + "@example.de",
    ],
)
def test_email_ungueltig(fields, adresse):
    assert validate_value(fields["email"], adresse) == "Bitte eine gültige E-Mail-Adresse angeben."


@pytest.mark.parametrize("wert", [None, 123, True, ["max@example.de"]])
def test_email_kein_text(fields, wert):
    assert validate_value(fields["email"], wert) == "Bitte eine E-Mail-Adresse angeben."


@pytest.mark.parametrize(
    "nummer",
    [
        "0170 1234567",
        "0170-1234567",
        "+49 170 1234567",
        "0049 170 1234567",
        "+49 (0)170 1234567",
        "030 1234567",
        "+371 21234567",
    ],
)
def test_telefonnummer_gueltig(fields, nummer):
    assert validate_value(fields["telefonnummer"], nummer) is None


@pytest.mark.parametrize(
    "nummer",
    ["", "abc", "123456", "0000000000", "0170", "+49", "+49 170 12345678901234"],
)
def test_telefonnummer_ungueltig(fields, nummer):
    assert validate_value(fields["telefonnummer"], nummer) == "Bitte eine gültige Telefonnummer angeben."


@pytest.mark.parametrize("wert", [None, 1701234567])
def test_telefonnummer_kein_text(fields, wert):
    assert validate_value(fields["telefonnummer"], wert) == "Bitte eine Telefonnummer angeben."