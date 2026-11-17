import pytest

from app.dialog import dialog_fields
from app.extraktion import extrahierbare_felder, extraktion_parsen
from app.schema import load_schema

SELBST = {"anmeldung_fuer": "selbst"}


@pytest.mark.parametrize(
    "text",
    ['{"vorname": ""}', '{"vorname": "   "}', '{"dialekte": []}', '{"vorname": null}'],
)
def test_leere_werte_gelten_als_nicht_genannt(text):
    assert extraktion_parsen(text) == {}


def test_nicht_leere_werte_bleiben():
    assert extraktion_parsen('{"vorname": "Sarah", "dialekte": ["platt"], "gewicht": 0}') == {
        "vorname": "Sarah",
        "dialekte": ["platt"],
        "gewicht": 0,
    }


def test_neue_felder_werden_aus_text_gelesen():
    felder = {f["field_id"] for f in extrahierbare_felder(dialog_fields(load_schema()), SELBST)}
    for erwartet in ("vorname", "nachname", "wohnort", "dialekte", "faehigkeiten", "projekt_rubriken"):
        assert erwartet in felder