from datetime import date

from app.dialog import dialog_fields
from app.schema import load_schema
from app.sedcard import alter_in_jahren, fortschritt_prozent, sedcard_bauen

HEUTE = date(2026, 11, 17)
FELDER = dialog_fields(load_schema())


def eintrag(karte, feld_id):
    return next(e for e in karte if e["field_id"] == feld_id)


# ---------- Alter ----------


def test_alter_vor_dem_geburtstag():
    assert alter_in_jahren(date(1977, 12, 1), HEUTE) == 48


def test_alter_am_geburtstag():
    assert alter_in_jahren(date(1977, 11, 17), HEUTE) == 49


# ---------- Sedcard ----------


def test_leere_antworten_ergeben_leere_karte():
    assert sedcard_bauen(FELDER, {}, HEUTE) == []


def test_sitzungsfelder_werden_nicht_angezeigt():
    antworten = {"anmeldung_fuer": "selbst", "person_ab_18": True, "zustimmung_eltern_at": "x"}
    assert sedcard_bauen(FELDER, antworten, HEUTE) == []


def test_auswahlwert_wird_zur_bezeichnung():
    karte = sedcard_bauen(FELDER, {"haarfarbe": "4"}, HEUTE)
    assert eintrag(karte, "haarfarbe") == {"field_id": "haarfarbe", "label": "Haarfarbe", "werte": ["braun"]}


def test_mehrfachauswahl_ergibt_mehrere_werte():
    karte = sedcard_bauen(FELDER, {"aussehen_typ": ["slawisch", "nordisch"]}, HEUTE)
    assert eintrag(karte, "aussehen_typ")["werte"] == ["slawisch", "nordisch"]
    karte = sedcard_bauen(FELDER, {"taetigkeit": ["10", "13"]}, HEUTE)
    assert eintrag(karte, "taetigkeit")["werte"] == ["Sänger:in", "Tänzer:in"]


def test_einheit_wandert_vom_label_zum_wert():
    karte = sedcard_bauen(FELDER, {"koerpergroesse": 180, "gewicht": 70}, HEUTE)
    assert eintrag(karte, "koerpergroesse") == {"field_id": "koerpergroesse", "label": "Körpergröße", "werte": ["180 cm"]}
    assert eintrag(karte, "gewicht")["werte"] == ["70 kg"]


def test_geburtsdatum_mit_alter():
    karte = sedcard_bauen(FELDER, {"geburtsdatum": "01.01.1977"}, HEUTE)
    assert eintrag(karte, "geburtsdatum")["werte"] == ["01.01.1977 (49 Jahre)"]


def test_bezeichnungen_aus_der_datenbank_werden_genutzt():
    bezeichnungen = {"sprache_1": {"5": "Englisch"}}
    karte = sedcard_bauen(FELDER, {"sprache_1": "5"}, HEUTE, bezeichnungen)
    assert eintrag(karte, "sprache_1")["werte"] == ["Englisch"]


def test_unbekannter_wert_bleibt_als_text():
    karte = sedcard_bauen(FELDER, {"sprache_1": "99"}, HEUTE)
    assert eintrag(karte, "sprache_1")["werte"] == ["99"]


def test_social_media_zeigt_plattform_und_profil():
    antworten = {"social_media": [{"plattform": "Instagram", "profilname": "sarah"}]}
    karte = sedcard_bauen(FELDER, antworten, HEUTE)
    assert eintrag(karte, "social_media")["werte"] == ["Instagram: sarah"]


def test_karte_folgt_der_schema_reihenfolge():
    karte = sedcard_bauen(FELDER, {"gewicht": 70, "geburtsdatum": "01.01.1977"}, HEUTE)
    assert [e["field_id"] for e in karte] == ["geburtsdatum", "gewicht"]


# ---------- Fortschritt ----------

A = {"field_id": "a", "type": "text", "required": True}
B = {"field_id": "b", "type": "text", "required": True}
C = {"field_id": "c", "type": "text", "required": True}
D = {"field_id": "d", "type": "text", "required": False, "depends_on": "a"}
REGEL = {"field_id": "r", "type": "cross_field_rule"}
BERECHNET = {"field_id": "p", "type": "boolean", "computed_from": "a"}


def test_fortschritt_nichts_beantwortet_ist_null():
    assert fortschritt_prozent([A, B], {}) == 0


def test_fortschritt_haelfte():
    assert fortschritt_prozent([A, B], {"a": 1}) == 50


def test_fortschritt_alles_beantwortet_ist_hundert():
    assert fortschritt_prozent([A, B], {"a": 1, "b": 2}) == 100


def test_fortschritt_uebersprungene_felder_zaehlen_als_erledigt():
    assert fortschritt_prozent([A, B, C], {"a": 1}, uebersprungen=["b"]) == 67


def test_fortschritt_abhaengiges_feld_zaehlt_erst_wenn_anwendbar():
    assert fortschritt_prozent([A, D], {}) == 0
    assert fortschritt_prozent([A, D], {"a": 1}) == 50


def test_fortschritt_regeln_und_berechnete_felder_zaehlen_nicht():
    assert fortschritt_prozent([A, REGEL, BERECHNET], {"a": 1, "p": True}) == 100


def test_fortschritt_ohne_felder_ist_null():
    assert fortschritt_prozent([], {}) == 0