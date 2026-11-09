import pytest

from app.schema import get_fields, load_schema
from app.validation import validate_value


@pytest.fixture(scope="module")
def fields():
    return get_fields(load_schema())


def test_telefonnummer(fields):
    f = fields["telefonnummer"]
    assert validate_value(f, "+49 170 1234567") is None
    assert validate_value(f, "0170-1234567") is None
    assert validate_value(f, "030 / 123456") is None
    assert validate_value(f, "abc") is not None
    assert validate_value(f, "12345") is not None
    assert validate_value(f, 1701234567) is not None  # Zahl statt Text


def test_boolean(fields):
    f = fields["person_ab_18"]
    assert validate_value(f, True) is None
    assert validate_value(f, False) is None
    assert validate_value(f, "true") is not None
    assert validate_value(f, 1) is not None


def test_timestamp(fields):
    f = fields["zustimmung_eltern_at"]
    assert validate_value(f, "2026-11-09T21:43:00") is None
    assert validate_value(f, "2026-11-09T21:43:00+01:00") is None
    assert validate_value(f, "09.11.2026 21:43") is not None
    assert validate_value(f, "gestern") is not None
    assert validate_value(f, 12345) is not None