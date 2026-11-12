from datetime import date

from app.anweisung import anweisung_fuer_antworten, systemanweisung_bauen
from app.dialog import antworten_ergaenzen, dialog_fields, ist_optional, next_field
from app.schema import load_schema

HEUTE = date(2026, 11, 12)

FELD = {"field_id": "haarfarbe", "label_de": "Welche Haarfarbe hast du?"}


def test_rolle_und_regeln_sind_immer_drin():
    text = systemanweisung_bauen(FELD)
    assert "starboxx" in text.lower()
    assert "keine ratschläge" in text.lower()


def test_aktuelle_frage_steht_drin():
    text = systemanweisung_bauen(FELD)
    assert "Welche Haarfarbe hast du?" in text


def test_ohne_label_wird_field_id_genommen():
    text = systemanweisung_bauen({"field_id": "haarfarbe"})
    assert "haarfarbe" in text


def test_optionales_feld_darf_uebersprungen_werden():
    text = systemanweisung_bauen(FELD, optional=True)
    assert "überspringen" in text.lower()


def test_pflichtfeld_darf_nicht_uebersprungen_werden():
    text = systemanweisung_bauen(FELD, optional=False)
    assert "überspringen" not in text.lower()


def test_ohne_feld_verabschiedet_sich_der_assistent():
    text = systemanweisung_bauen(None)
    assert "verabschiede" in text.lower()
    assert "haarfarbe" not in text.lower()


def test_anweisung_fragt_nach_dem_naechsten_feld():
    felder = dialog_fields(load_schema())
    erstes = next_field(felder, antworten_ergaenzen({}, HEUTE))
    text = anweisung_fuer_antworten(felder, {}, HEUTE)
    assert (erstes.get("label_de") or erstes["field_id"]) in text


def test_anweisung_kennt_pflicht_und_optional():
    felder = dialog_fields(load_schema())
    antworten = antworten_ergaenzen({}, HEUTE)
    erstes = next_field(felder, antworten)
    text = anweisung_fuer_antworten(felder, {}, HEUTE)
    assert ("überspringen" in text.lower()) == ist_optional(erstes, antworten)