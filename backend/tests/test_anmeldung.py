import json
from pathlib import Path

from app.regeln import darf_weiter, ist_gueltige_anmeldung

SCHEMA = Path(__file__).resolve().parents[1] / "app" / "feldschema.json"


def sitzungsfeld(field_id: str) -> dict:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    return next(f for f in schema["sitzung"]["fields"] if f["field_id"] == field_id)


def test_selbst_ist_gueltig():
    assert ist_gueltige_anmeldung("selbst") is True


def test_kind_ist_gueltig():
    assert ist_gueltige_anmeldung("kind") is True


def test_unbekannter_wert_ist_ungueltig():
    assert ist_gueltige_anmeldung("xyz") is False


def test_andere_ist_nicht_mehr_gueltig():
    assert ist_gueltige_anmeldung("andere") is False


def test_leere_zeichenfolge_ist_ungueltig():
    assert ist_gueltige_anmeldung("") is False


def test_andere_darf_nicht_weiter():
    assert darf_weiter("andere", False, True) is False


def test_schema_bietet_nur_selbst_und_kind_an():
    optionen = [o["value"] for o in sitzungsfeld("anmeldung_fuer")["options"]]
    assert optionen == ["selbst", "kind"]


def test_zustimmung_der_eltern_wird_nur_bei_selbst_gefragt():
    ask_if = sitzungsfeld("zustimmung_eltern_at")["ask_if"]
    assert ask_if["anmeldung_fuer"] == "selbst"