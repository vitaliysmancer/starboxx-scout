from datetime import date

from app.dialog import (
    antworten_ergaenzen,
    darf_uebersprungen,
    dialog_fields,
    is_applicable,
    next_field,
)
from app.schema import load_schema

KONFEKTION = {
    "field_id": "konfektion",
    "ask_if": {"field": "taetigkeit", "contains_any": ["3", "4"]},
}
TAETIGKEIT = {"field_id": "taetigkeit", "type": "multi_choice"}
ZUSTIMMUNG_FELD = {
    "field_id": "zustimmung_eltern_at",
    "ask_if": {"anmeldung_fuer": ["selbst", "andere"], "person_ab_18": False},
}
HEUTE = date(2026, 11, 7)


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


def test_dialog_fields_enthaelt_alle_48_felder():
    felder = dialog_fields(load_schema())
    assert len(felder) == 48


def test_ergaenzen_erwachsen():
    ergebnis = antworten_ergaenzen({"geburtsdatum": "01.01.2000"}, HEUTE)
    assert ergebnis["person_ab_18"] is True


def test_ergaenzen_minderjaehrig():
    ergebnis = antworten_ergaenzen({"geburtsdatum": "01.01.2012"}, HEUTE)
    assert ergebnis["person_ab_18"] is False


def test_ergaenzen_ohne_geburtsdatum():
    ergebnis = antworten_ergaenzen({"anmeldung_fuer": "selbst"}, HEUTE)
    assert "person_ab_18" not in ergebnis


def test_ergaenzen_veraendert_original_nicht():
    original = {"geburtsdatum": "01.01.2000"}
    antworten_ergaenzen(original, HEUTE)
    assert "person_ab_18" not in original


def test_ergaenzen_ungueltiges_datum():
    ergebnis = antworten_ergaenzen({"geburtsdatum": "kein datum"}, HEUTE)
    assert "person_ab_18" not in ergebnis


def test_zustimmung_wird_bei_selbst_minderjaehrig_gefragt():
    antworten = {"anmeldung_fuer": "selbst", "person_ab_18": False}
    assert is_applicable(ZUSTIMMUNG_FELD, antworten) is True


def test_zustimmung_wird_bei_andere_minderjaehrig_gefragt():
    antworten = {"anmeldung_fuer": "andere", "person_ab_18": False}
    assert is_applicable(ZUSTIMMUNG_FELD, antworten) is True


def test_zustimmung_wird_bei_kind_nicht_gefragt():
    antworten = {"anmeldung_fuer": "kind", "person_ab_18": False}
    assert is_applicable(ZUSTIMMUNG_FELD, antworten) is False


def test_zustimmung_wird_bei_andere_volljaehrig_nicht_gefragt():
    antworten = {"anmeldung_fuer": "andere", "person_ab_18": True}
    assert is_applicable(ZUSTIMMUNG_FELD, antworten) is False


def test_next_field_ueberspringt_gemerkte_felder():
    felder = [
        {"field_id": "a", "type": "text"},
        {"field_id": "b", "type": "text"},
    ]
    assert next_field(felder, {}, uebersprungen=["a"])["field_id"] == "b"


def test_next_field_ohne_uebersprungen_wie_bisher():
    felder = [{"field_id": "a", "type": "text"}]
    assert next_field(felder, {})["field_id"] == "a"


def test_uebersprungenes_feld_ist_keine_antwort_fuer_abhaengige():
    felder = [
        {"field_id": "sprache_1", "type": "single_choice", "required": False},
        {
            "field_id": "sprachkenntnis_1",
            "type": "single_choice",
            "required": False,
            "depends_on": "sprache_1",
        },
        {"field_id": "ende", "type": "text"},
    ]
    assert next_field(felder, {}, uebersprungen=["sprache_1"])["field_id"] == "ende"


def test_pflichtfeld_darf_nicht_uebersprungen_werden():
    feld = {"field_id": "x", "type": "text", "required": True}
    assert darf_uebersprungen(feld, {}) is False


def test_freiwilliges_feld_darf_uebersprungen_werden():
    feld = {"field_id": "x", "type": "text", "required": False}
    assert darf_uebersprungen(feld, {}) is True


def test_feld_ohne_required_gilt_als_pflicht():
    feld = {"field_id": "x", "type": "text"}
    assert darf_uebersprungen(feld, {}) is False


def test_feld_mit_erfuellter_pflichtbedingung_darf_nicht_uebersprungen_werden():
    feld = {
        "field_id": "konfektion",
        "type": "single_choice",
        "required": False,
        "ask_if": {"field": "taetigkeit", "contains_any": ["3"]},
    }
    assert darf_uebersprungen(feld, {"taetigkeit": ["3"]}) is False


def test_angebotenes_feld_darf_uebersprungen_werden():
    feld = {
        "field_id": "konfektion",
        "type": "single_choice",
        "required": False,
        "ask_if": {"field": "taetigkeit", "contains_any": ["3"]},
        "offer_if": {"field": "taetigkeit", "contains_any": ["2"]},
    }
    assert darf_uebersprungen(feld, {"taetigkeit": ["2"]}) is True


def test_zustimmung_der_eltern_darf_nicht_uebersprungen_werden():
    feld = {
        "field_id": "zustimmung_eltern_at",
        "type": "timestamp",
        "required": False,
        "ask_if": {"anmeldung_fuer": ["selbst", "andere"], "person_ab_18": False},
    }
    antworten = {"anmeldung_fuer": "selbst", "person_ab_18": False}
    assert darf_uebersprungen(feld, antworten) is False