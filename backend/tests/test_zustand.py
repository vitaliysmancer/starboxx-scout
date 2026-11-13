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


def test_typ_wird_mitgeliefert():
    feld = {
        "field_id": "koerpergroesse",
        "label_de": "Körpergröße",
        "type": "integer",
        "required": True,
    }
    zustand = frage_zustand([feld], {}, HEUTE)
    assert zustand["typ"] == "integer"


def test_optionen_aus_dem_schema_kommen_als_id_und_label():
    feld = {
        "field_id": "haarfarbe",
        "label_de": "Haarfarbe",
        "type": "single_choice",
        "required": True,
        "options": [
            {"value": "2", "label_de": "blond"},
            {"value": "3", "label_de": "dunkelblond"},
        ],
    }
    zustand = frage_zustand([feld], {}, HEUTE)
    assert zustand["optionen"] == [
        {"id": "2", "label": "blond"},
        {"id": "3", "label": "dunkelblond"},
    ]


def test_ohne_optionen_im_schema_ist_optionen_none():
    feld = {
        "field_id": "gewicht",
        "label_de": "Gewicht",
        "type": "integer",
        "required": True,
    }
    zustand = frage_zustand([feld], {}, HEUTE)
    assert zustand["optionen"] is None


def test_erste_frage_ist_anmeldung_mit_drei_optionen():
    felder = dialog_fields(load_schema())
    zustand = frage_zustand(felder, {}, HEUTE)
    assert zustand["field_id"] == "anmeldung_fuer"
    assert zustand["typ"] == "single_choice"
    assert [o["id"] for o in zustand["optionen"]] == ["selbst", "kind", "andere"]


def test_optionen_quelle_fuer_sprache():
    feld = {
        "field_id": "sprache_1",
        "label_de": "Sprache 1",
        "type": "single_choice",
        "required": False,
        "options_source": "id_sprache",
    }
    zustand = frage_zustand([feld], {}, HEUTE)
    assert zustand["optionen_quelle"] == "sprachen"
    assert zustand["optionen"] is None


def test_optionen_quelle_fehlt_bei_statischen_optionen():
    feld = {
        "field_id": "haarfarbe",
        "label_de": "Haarfarbe",
        "type": "single_choice",
        "required": True,
        "options_source": "id_haarfarbe",
        "options": [{"value": "2", "label_de": "blond"}],
    }
    zustand = frage_zustand([feld], {}, HEUTE)
    assert zustand["optionen_quelle"] is None
    assert zustand["optionen"] == [{"id": "2", "label": "blond"}]


def test_ueberspringbar_bei_freiwilligem_feld():
    feld = {"field_id": "beruf", "label_de": "Beruf", "type": "text", "required": False}
    assert frage_zustand([feld], {}, HEUTE)["ueberspringbar"] is True


def test_nicht_ueberspringbar_bei_pflichtfeld():
    feld = {"field_id": "gewicht", "label_de": "Gewicht", "type": "integer", "required": True}
    assert frage_zustand([feld], {}, HEUTE)["ueberspringbar"] is False


def test_uebersprungenes_feld_wird_nicht_nochmal_gefragt():
    beruf = {"field_id": "beruf", "label_de": "Beruf", "type": "text", "required": False}
    gewicht = {"field_id": "gewicht", "label_de": "Gewicht", "type": "integer", "required": True}
    zustand = frage_zustand([beruf, gewicht], {}, HEUTE, uebersprungen=["beruf"])
    assert zustand["field_id"] == "gewicht"


def test_alles_uebersprungen_ist_fertig():
    beruf = {"field_id": "beruf", "label_de": "Beruf", "type": "text", "required": False}
    zustand = frage_zustand([beruf], {}, HEUTE, uebersprungen=["beruf"])
    assert zustand == {"fertig": True, "hinweise": []}