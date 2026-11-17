import pytest

from app.schema import get_fields, load_schema
from app.validation import validate_value


@pytest.fixture(scope="module")
def telefon():
    return get_fields(load_schema())["telefonnummer"]


@pytest.mark.parametrize("nummer", ["0170 ABCDEFG", "1-800-FLOWERS", "0170 1234567 ext 12"])
def test_buchstaben_in_der_nummer_sind_ungueltig(telefon, nummer):
    assert validate_value(telefon, nummer) == "Bitte eine gültige Telefonnummer angeben."