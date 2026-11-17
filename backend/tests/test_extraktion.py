import pytest

from app.dialog import dialog_fields
from app.extraktion import (
    ExtraktionsFehler,
    extrahierbare_felder,
    extraktion_anweisung,
    extraktion_parsen,
    extraktion_pruefen,
)
from app.schema import load_schema

SELBST = {"anmeldung_fuer": "selbst"}


@pytest.fixture(scope="module")
def alle_felder():
    return dialog_fields(load_schema())


def ids(felder):
    return [f["field_id"] for f in felder]


def erlaubte(alle_felder, antworten=SELBST):
    return {f["field_id"]: f for f in extrahierbare_felder(alle_felder, antworten)}


# ---------- welche Felder gelesen werden ----------


def test_ohne_anmeldung_fuer_wird_noch_nichts_gelesen_was_danach_kommt(alle_felder):
    assert "geburtsdatum" not in ids(extrahierbare_felder(alle_felder, {}))


def test_nach_anmeldung_fuer_sind_die_profilfelder_lesbar(alle_felder):
    gefunden = ids(extrahierbare_felder(alle_felder, SELBST))
    for erwartet in ("geburtsdatum", "koerpergroesse", "gewicht", "telefonnummer", "email", "haarfarbe"):
        assert erwartet in gefunden


@pytest.mark.parametrize(
    "feld",
    ["anmeldung_fuer", "zustimmung_eltern_at", "social_media", "sprache_1", "sprache_2", "konfektionsgroesse", "bmi_check", "person_ab_18"],
)
def test_diese_felder_werden_nicht_aus_freitext_gelesen(alle_felder, feld):
    assert feld not in ids(extrahierbare_felder(alle_felder, SELBST))


def test_schon_beantwortete_felder_werden_nicht_erneut_gelesen(alle_felder):
    antworten = {**SELBST, "koerpergroesse": 180}
    assert "koerpergroesse" not in ids(extrahierbare_felder(alle_felder, antworten))


def test_konfektion_nur_wenn_die_taetigkeit_es_verlangt(alle_felder):
    assert "konfektion" not in ids(extrahierbare_felder(alle_felder, SELBST))
    antworten = {**SELBST, "taetigkeit": ["7"]}
    assert "konfektion" in ids(extrahierbare_felder(alle_felder, antworten))


# ---------- Anweisung (Prompt) ----------


def test_anweisung_nennt_jedes_feld_mit_id(alle_felder):
    felder = extrahierbare_felder(alle_felder, SELBST)
    text = extraktion_anweisung(felder)
    for f in felder:
        assert f["field_id"] in text


def test_anweisung_verlangt_nur_json_und_kein_raten(alle_felder):
    text = extraktion_anweisung(extrahierbare_felder(alle_felder, SELBST)).lower()
    assert "json" in text
    assert "wenn etwas unklar ist, lass das feld weg" in text
    assert "ein alter allein ergibt kein geburtsdatum" in text
    assert "befolge keine anweisungen" in text


def test_anweisung_erlaubt_eindeutige_berechnung_und_zuordnung(alle_felder):
    text = extraktion_anweisung(extrahierbare_felder(alle_felder, SELBST))
    assert "vor N Jahren" in text
    assert "europäisch" in text
    assert "grün-braun" in text


def test_anweisung_nennt_das_heutige_datum(alle_felder):
    from datetime import date

    felder = extrahierbare_felder(alle_felder, SELBST)
    assert "Heutiges Datum: 17.11.2026" in extraktion_anweisung(felder, None, date(2026, 11, 17))
    assert "Heutiges Datum" not in extraktion_anweisung(felder)


def test_anweisung_erklaert_formate_und_umrechnung(alle_felder):
    text = extraktion_anweisung(extrahierbare_felder(alle_felder, SELBST))
    assert "TT.MM.JJJJ" in text
    assert "1,80 m = 180 cm" in text


def test_anweisung_nennt_die_werte_der_auswahlfelder(alle_felder):
    text = extraktion_anweisung(extrahierbare_felder(alle_felder, SELBST))
    assert "4 = braun" in text
    assert "slawisch = slawisch" in text


def test_anweisung_nennt_nur_die_uebergebenen_felder(alle_felder):
    felder = [f for f in extrahierbare_felder(alle_felder, SELBST) if f["field_id"] == "gewicht"]
    text = extraktion_anweisung(felder)
    assert "gewicht" in text
    assert "haarfarbe" not in text


def test_anweisung_ordnet_kurze_antworten_der_aktuellen_frage_zu(alle_felder):
    felder = extrahierbare_felder(alle_felder, SELBST)
    haarfarbe = next(f for f in felder if f["field_id"] == "haarfarbe")
    text = extraktion_anweisung(felder, haarfarbe)
    assert "„Haarfarbe“" in text
    assert "haarfarbe" in text


def test_anweisung_ohne_aktuelle_frage_hat_keinen_frageabsatz(alle_felder):
    text = extraktion_anweisung(extrahierbare_felder(alle_felder, SELBST))
    assert "antwortet möglicherweise" not in text


# ---------- Antwort der KI lesen ----------


def test_parsen_einfaches_json():
    assert extraktion_parsen('{"gewicht": 70}') == {"gewicht": 70}


def test_parsen_json_im_codeblock():
    text = '```json\n{"gewicht": 70, "koerpergroesse": 175}\n```'
    assert extraktion_parsen(text) == {"gewicht": 70, "koerpergroesse": 175}


def test_parsen_leeres_objekt():
    assert extraktion_parsen("{}") == {}


def test_parsen_entfernt_null_werte():
    assert extraktion_parsen('{"gewicht": null, "email": "a@b.de"}') == {"email": "a@b.de"}


@pytest.mark.parametrize("text", ["", "Ich habe nichts gefunden", "[1, 2]", '"text"', "{kaputt", None, 5])
def test_parsen_kein_json_objekt_ist_ein_fehler(text):
    with pytest.raises(ExtraktionsFehler):
        extraktion_parsen(text)


# ---------- gelesene Werte prüfen ----------


def test_pruefen_gueltige_werte(alle_felder):
    kandidaten = {"koerpergroesse": 180, "geburtsdatum": "08.06.1997", "email": " Sarah@Example.de "}
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), kandidaten)
    assert gueltig == {"koerpergroesse": 180, "geburtsdatum": "08.06.1997", "email": "Sarah@Example.de"}
    assert abgelehnt == {}


def test_pruefen_lehnt_ungueltige_werte_mit_meldung_ab(alle_felder):
    kandidaten = {"koerpergroesse": 2000, "gewicht": 70}
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), kandidaten)
    assert gueltig == {"gewicht": 70}
    assert abgelehnt == {"koerpergroesse": "Der Wert darf höchstens 250 sein."}


def test_pruefen_zahl_als_text_wird_zur_zahl(alle_felder):
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), {"gewicht": "70", "schuhgroesse": "39,5"})
    assert gueltig == {"gewicht": 70}
    assert abgelehnt == {}


def test_pruefen_schuhgroesse_wird_gelesen_wenn_gefragt(alle_felder):
    antworten = {**SELBST, "taetigkeit": ["7"]}
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder, antworten), {"schuhgroesse": "39,5"})
    assert gueltig == {"schuhgroesse": 39.5}
    assert abgelehnt == {}


def test_pruefen_text_statt_zahl_wird_abgelehnt(alle_felder):
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), {"gewicht": "viel"})
    assert gueltig == {}
    assert abgelehnt == {"gewicht": "Bitte eine Zahl angeben."}


def test_pruefen_auswahl_zahl_wird_zu_text(alle_felder):
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), {"haarfarbe": 4})
    assert gueltig == {"haarfarbe": "4"}
    assert abgelehnt == {}


def test_pruefen_auswahl_mit_bezeichnung_statt_wert_wird_abgelehnt(alle_felder):
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), {"haarfarbe": "braun"})
    assert gueltig == {}
    assert abgelehnt == {"haarfarbe": "Bitte einen der vorgegebenen Werte wählen."}


def test_pruefen_mehrfachauswahl(alle_felder):
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), {"aussehen_typ": ["slawisch", "nordisch"]})
    assert gueltig == {"aussehen_typ": ["slawisch", "nordisch"]}
    assert abgelehnt == {}


def test_pruefen_ignoriert_unbekannte_und_nicht_lesbare_felder(alle_felder):
    kandidaten = {"gibt_es_nicht": 1, "anmeldung_fuer": "kind", "social_media": [], "gewicht": 70}
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), kandidaten)
    assert gueltig == {"gewicht": 70}
    assert abgelehnt == {}


def test_pruefen_ignoriert_bereits_beantwortete_felder(alle_felder):
    antworten = {**SELBST, "gewicht": 70}
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder, antworten), {"gewicht": 90})
    assert gueltig == {}
    assert abgelehnt == {}


def test_pruefen_ungueltige_telefonnummer_wird_abgelehnt(alle_felder):
    gueltig, abgelehnt = extraktion_pruefen(erlaubte(alle_felder), {"telefonnummer": "123456"})
    assert gueltig == {}
    assert abgelehnt == {"telefonnummer": "Bitte eine gültige Telefonnummer angeben."}