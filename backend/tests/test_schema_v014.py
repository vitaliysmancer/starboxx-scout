from datetime import date

import pytest

from app.anweisung import FRAGE_HINWEISE
from app.dialog import darf_uebersprungen, dialog_fields, is_applicable
from app.profil import antworten_aus_profil, profil_werte
from app.schema import load_schema
from app.sedcard import sedcard_bauen
from app.validation import validate_value

SCHEMA = load_schema()
FELDER = dialog_fields(SCHEMA)
NACH_ID = {f["field_id"]: f for f in FELDER}
IDS = [f["field_id"] for f in FELDER]

# Tätigkeiten: 2 TV-Kandidat, 3 Komparse, 4 Kleindarsteller, 5 Schauspieler, 6 Synchronsprecher,
# 7 Model, 8 Laufsteg, 9 Moderator, 10 Sänger, 11 Doppelgänger, 12 Unterhaltung, 13 Tänzer,
# 14 Musiker, 15 Hand-/Fußmodel, 16 Familie, 17 Influencer, 18 Publikum
ALLE = [str(i) for i in range(2, 19)]

ANGEBOT = {
    "taille": {"5", "7", "8", "11", "13"},
    "huefte": {"5", "7", "8", "11", "13"},
    "kuenstlername": {"5", "6", "9", "10", "12", "14", "17"},
    "schauspielausbildung": {"3", "4", "5", "6"},
    "vita": {"2", "3", "4", "5", "6", "9", "10", "12", "14", "17"},
    "musikalische_faehigkeiten": {"10", "12", "14"},
    "sportarten": {"3", "4", "5", "11", "13"},
    "kinderanzahl": {"16"},
    "zwilling": {"11", "16"},
    "bemerkungen": set(ALLE),
}

TEXTFELDER = {
    "kuenstlername": 100,
    "schauspielausbildung": 300,
    "vita": 1000,
    "musikalische_faehigkeiten": 300,
    "sportarten": 300,
    "bemerkungen": 500,
}


def test_schema_hat_die_version_0_14():
    assert SCHEMA["_version"] == "0.14"


def test_dialog_hat_48_felder():
    assert len(FELDER) == 48


@pytest.mark.parametrize("feld_id", list(ANGEBOT))
def test_neue_felder_sind_freiwillig(feld_id):
    assert NACH_ID[feld_id]["required"] is False
    assert "ask_if" not in NACH_ID[feld_id]


@pytest.mark.parametrize("feld_id, typ", [
    ("taille", "integer"),
    ("huefte", "integer"),
    ("kinderanzahl", "integer"),
    ("zwilling", "single_choice"),
    *[(f, "text") for f in TEXTFELDER],
])
def test_typen(feld_id, typ):
    assert NACH_ID[feld_id]["type"] == typ


# ---------- Abfrage nach Tätigkeit ----------


@pytest.mark.parametrize("feld_id", list(ANGEBOT))
@pytest.mark.parametrize("taetigkeit", ALLE)
def test_feld_wird_nur_bei_passender_taetigkeit_angeboten(feld_id, taetigkeit):
    antworten = {"taetigkeit": [taetigkeit]}
    erwartet = taetigkeit in ANGEBOT[feld_id]
    assert is_applicable(NACH_ID[feld_id], antworten) is erwartet


@pytest.mark.parametrize("feld_id", list(ANGEBOT))
def test_angebotene_felder_duerfen_uebersprungen_werden(feld_id):
    antworten = {"taetigkeit": [sorted(ANGEBOT[feld_id])[0]]}
    assert darf_uebersprungen(NACH_ID[feld_id], antworten) is True


def test_ohne_taetigkeit_wird_nichts_angeboten():
    for feld_id in ANGEBOT:
        assert is_applicable(NACH_ID[feld_id], {}) is False


def test_mehrere_taetigkeiten_zusammen():
    antworten = {"taetigkeit": ["10", "16"]}
    assert is_applicable(NACH_ID["musikalische_faehigkeiten"], antworten) is True
    assert is_applicable(NACH_ID["kinderanzahl"], antworten) is True
    assert is_applicable(NACH_ID["taille"], antworten) is False


# ---------- Reihenfolge ----------


def test_taille_und_huefte_stehen_nach_dem_brustumfang():
    assert IDS.index("brustumfang") < IDS.index("taille") < IDS.index("huefte") < IDS.index("sprache_1")


def test_neue_angaben_stehen_vor_dem_beruf():
    kette = [
        "projekt_rubriken", "kuenstlername", "schauspielausbildung", "vita",
        "sportarten", "musikalische_faehigkeiten", "kinderanzahl", "zwilling",
        "bemerkungen", "beruf",
    ]
    positionen = [IDS.index(f) for f in kette]
    assert positionen == sorted(positionen)


def test_kontakt_bleibt_am_ende():
    assert IDS[-3:] == ["telefonnummer", "email", "mobilnummer"]


# ---------- Prüfung ----------


@pytest.mark.parametrize("feld_id", ["taille", "huefte"])
def test_umfang_von_25_bis_180(feld_id):
    feld = NACH_ID[feld_id]
    assert validate_value(feld, 70) is None
    assert validate_value(feld, 25) is None
    assert validate_value(feld, 180) is None
    assert validate_value(feld, 24) is not None
    assert validate_value(feld, 181) is not None
    assert validate_value(feld, "70") is not None


def test_kinderanzahl_von_0_bis_20():
    feld = NACH_ID["kinderanzahl"]
    assert validate_value(feld, 0) is None
    assert validate_value(feld, 20) is None
    assert validate_value(feld, -1) is not None
    assert validate_value(feld, 21) is not None


def test_zwilling_ja_oder_nein():
    feld = NACH_ID["zwilling"]
    assert [o["value"] for o in feld["options"]] == ["ja", "nein"]
    assert [o["label_de"] for o in feld["options"]] == ["Ja", "Nein"]
    assert validate_value(feld, "ja") is None
    assert validate_value(feld, "vielleicht") is not None


@pytest.mark.parametrize("feld_id, grenze", list(TEXTFELDER.items()))
def test_textfelder_haben_eine_grenze(feld_id, grenze):
    feld = NACH_ID[feld_id]
    assert validate_value(feld, "x" * grenze) is None
    assert validate_value(feld, "x" * (grenze + 1)) is not None


# ---------- Speicherung ----------

PROFIL_ANTWORTEN = {
    "taille": 70,
    "huefte": 95,
    "kuenstlername": " Sarah M. ",
    "schauspielausbildung": "Schauspielschule Berlin",
    "vita": "Statistenrolle in einer Serie",
    "sportarten": "Reiten, Tennis",
    "musikalische_faehigkeiten": "Klavier",
    "kinderanzahl": 0,
    "zwilling": "nein",
    "bemerkungen": "Ich bin flexibel.",
}


def test_neue_felder_werden_in_die_profilspalten_geschrieben():
    ergebnis = profil_werte(PROFIL_ANTWORTEN)
    assert ergebnis == {**PROFIL_ANTWORTEN, "kuenstlername": "Sarah M."}


def test_neue_felder_werden_beim_lesen_wieder_zu_antworten():
    zeile = {**PROFIL_ANTWORTEN}
    assert antworten_aus_profil(zeile) == PROFIL_ANTWORTEN


def test_null_kinder_geht_beim_lesen_nicht_verloren():
    assert antworten_aus_profil({"kinderanzahl": 0}) == {"kinderanzahl": 0}


def test_leere_texte_werden_beim_lesen_ausgelassen():
    assert antworten_aus_profil({"vita": "", "sportarten": None}) == {}


# ---------- Anzeige und Texte ----------


def test_sedcard_zeigt_taille_mit_einheit():
    karte = sedcard_bauen(FELDER, {"taille": 70, "zwilling": "ja"}, date(2026, 11, 26))
    assert karte == [
        {"field_id": "taille", "label": "Taille", "werte": ["70 cm"]},
        {"field_id": "zwilling", "label": "Zwilling", "werte": ["Ja"]},
    ]


@pytest.mark.parametrize("feld_id", list(ANGEBOT))
def test_neue_felder_haben_einen_hinweis(feld_id):
    assert feld_id in FRAGE_HINWEISE


def test_vita_ist_die_bisherige_erfahrung():
    assert "Erfahrung" in FRAGE_HINWEISE["vita"]


def test_zwilling_meint_die_person_selbst():
    assert "Zwilling" in FRAGE_HINWEISE["zwilling"]