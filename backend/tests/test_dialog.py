from app.dialog import dialog_fields, is_applicable, next_field
from app.schema import load_schema

KONFEKTION = {
    "field_id": "konfektion",
    "ask_if": {"field": "taetigkeit", "contains_any": ["3", "4"]},
}
TAETIGKEIT = {"field_id": "taetigkeit", "type": "multi_choice"}


def test_feld_ohne_bedingung_ist_anwendbar():
    feld = {"field_id": "haarfarbe", "type": "single_choice"}
    assert is_applicable(feld, {}) is True


def test_depends_on_ohne_antwort():
    feld = {"field_id": "sprachkenntnis_1", "depends_on": "sprache_1"}
    assert is_applicable(feld, {}) is False


def test_depends_on_mit_antwort():
    feld = {"field_id": "sprachkenntnis_1", "depends_on": "sprache_1"}
    assert is_applicable(feld, {"sprache_1": "5"}) is True


def test_ask_if_a_treffer():
    assert is_applicable(KONFEKTION, {"taetigkeit": ["3", "10"]}) is True


def test_ask_if_a_kein_treffer():
    assert is_applicable(KONFEKTION, {"taetigkeit": ["6"]}) is False


def test_ask_if_a_ohne_antwort():
    assert is_applicable(KONFEKTION, {}) is False


def test_ask_if_b_erfuellt():
    feld = {
        "field_id": "zustimmung_eltern_at",
        "ask_if": {"anmeldung_fuer": "selbst", "person_ab_18": False},
    }
    antworten = {"anmeldung_fuer": "selbst", "person_ab_18": False}
    assert is_applicable(feld, antworten) is True


def test_ask_if_b_nicht_erfuellt():
    feld = {
        "field_id": "zustimmung_eltern_at",
        "ask_if": {"anmeldung_fuer": "selbst", "person_ab_18": False},
    }
    antworten = {"anmeldung_fuer": "selbst", "person_ab_18": True}
    assert is_applicable(feld, antworten) is False


def test_ask_after():
    feld = {"field_id": "geburtsdatum", "ask_after": "anmeldung_fuer"}
    assert is_applicable(feld, {}) is False
    assert is_applicable(feld, {"anmeldung_fuer": "kind"}) is True


def test_regel_und_berechnetes_feld_werden_nicht_gefragt():
    regel = {"field_id": "bmi_check", "type": "cross_field_rule"}
    berechnet = {"field_id": "person_ab_18", "computed_from": "geburtsdatum"}
    assert is_applicable(regel, {}) is False
    assert is_applicable(berechnet, {}) is False


def test_next_field_ueberspringt_nicht_anwendbare():
    felder = [KONFEKTION, TAETIGKEIT]
    assert next_field(felder, {})["field_id"] == "taetigkeit"


def test_next_field_konfektion_kommt_nach_taetigkeit():
    felder = [KONFEKTION, TAETIGKEIT]
    assert next_field(felder, {"taetigkeit": ["3"]})["field_id"] == "konfektion"


def test_next_field_alles_beantwortet():
    felder = [KONFEKTION, TAETIGKEIT]
    antworten = {"taetigkeit": ["6"]}
    assert next_field(felder, antworten) is None


def test_dialog_fields_beginnt_mit_sitzungsfeldern():
    felder = dialog_fields(load_schema())
    assert felder[0]["field_id"] == "anmeldung_fuer"


def test_dialog_fields_enthaelt_alle_25_felder():
    felder = dialog_fields(load_schema())
    assert len(felder) == 25