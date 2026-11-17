from datetime import date

from app.dialog import antworten_ergaenzen, dialog_fields, next_field, next_fields
from app.schema import load_schema

FELDER = dialog_fields(load_schema())
HEUTE = date(2026, 11, 17)


def ids(felder):
    return [f["field_id"] for f in felder]


def test_geburtsdatum_ist_die_erste_frage_nach_der_anmeldung():
    ergaenzt = antworten_ergaenzen({"anmeldung_fuer": "selbst"}, HEUTE)
    assert next_field(FELDER, ergaenzt, [])["field_id"] == "geburtsdatum"


def test_bei_kind_ist_geburtsdatum_ebenfalls_die_erste_frage():
    ergaenzt = antworten_ergaenzen({"anmeldung_fuer": "kind"}, HEUTE)
    assert ids(next_fields(FELDER, ergaenzt, [], 2))[0] == "geburtsdatum"


def test_minderjaehrig_selbst_fragt_nach_dem_datum_zuerst_die_zusicherung():
    antworten = {"anmeldung_fuer": "selbst", "geburtsdatum": "15.05.2012"}
    ergaenzt = antworten_ergaenzen(antworten, HEUTE)
    assert next_field(FELDER, ergaenzt, [])["field_id"] == "zustimmung_eltern_at"


def test_nach_dem_datum_geht_es_mit_der_taetigkeit_weiter():
    antworten = {"anmeldung_fuer": "selbst", "geburtsdatum": "15.05.1990"}
    ergaenzt = antworten_ergaenzen(antworten, HEUTE)
    assert next_field(FELDER, ergaenzt, [])["field_id"] == "taetigkeit"