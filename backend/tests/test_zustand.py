from datetime import date, datetime

from app.dialog import antworten_ergaenzen, dialog_fields, ist_optional, next_field
from app.schema import load_schema
from app.zustand import antworten_aus_sitzung, frage_zustand

HEUTE = date(2026, 11, 12)


def test_ohne_felder_ist_fertig():
    assert frage_zustand([], {}, HEUTE) == {"fertig": True, "hinweise": []}


def test_naechstes_feld_wird_genannt():
    felder = dialog_fields(load_schema())
    erwartet = next_field(felder, antworten_ergaenzen({}, HEUTE))
    zustand = frage_zustand(felder, {}, HEUTE)
    assert zustand["fertig"] is False
    assert zustand["field_id"] == erwartet["field_id"]
    assert zustand["label"] == erwartet.get("label_de")


def test_optional_passt_zum_feld():
    felder = dialog_fields(load_schema())
    antworten = antworten_ergaenzen({}, HEUTE)
    erwartet = next_field(felder, antworten)
    zustand = frage_zustand(felder, {}, HEUTE)
    assert zustand["optional"] == ist_optional(erwartet, antworten)


def test_sitzung_ohne_angaben_ist_leer():
    sitzung = {"anmeldung_fuer": None, "zustimmung_eltern_at": None}
    assert antworten_aus_sitzung(sitzung) == {}


def test_anmeldung_wird_uebernommen():
    sitzung = {"anmeldung_fuer": "andere", "zustimmung_eltern_at": None}
    assert antworten_aus_sitzung(sitzung) == {"anmeldung_fuer": "andere"}


def test_zustimmung_wird_zu_true():
    sitzung = {"anmeldung_fuer": None, "zustimmung_eltern_at": datetime(2026, 11, 12)}
    assert antworten_aus_sitzung(sitzung) == {"zustimmung_eltern_at": True}