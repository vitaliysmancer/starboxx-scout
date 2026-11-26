import pytest

from app.anweisung import DIALOG_FRAGEN, DIALOG_KOMMENTAR, FRAGE_HINWEISE, dialog_anweisung

SPRACHFELDER = {
    "sprache_1": "Sprache 1",
    "sprachkenntnis_1": "Sprachkenntnis 1",
    "sprache_2": "Sprache 2",
    "sprachkenntnis_2": "Sprachkenntnis 2",
}


def feld(field_id, label):
    return {"field_id": field_id, "label_de": label}


def test_sprachfelder_haben_einen_hinweis():
    for field_id in SPRACHFELDER:
        assert field_id in FRAGE_HINWEISE


def test_sprachhinweise_verbieten_die_nummer_aus_der_bezeichnung():
    for field_id, label in SPRACHFELDER.items():
        hinweis = FRAGE_HINWEISE[field_id]
        assert f"„{label}“" in hinweis
        assert "nie" in hinweis.lower()


def test_sprachhinweise_geben_eine_natuerliche_beispielfrage():
    for field_id in SPRACHFELDER:
        assert "zum Beispiel „" in FRAGE_HINWEISE[field_id]


def test_sprachhinweise_zaehlen_keine_sprachen_auf():
    for field_id in SPRACHFELDER:
        hinweis = FRAGE_HINWEISE[field_id].lower()
        assert "englisch" not in hinweis
        assert "spanisch" not in hinweis


def test_hinweis_steht_in_der_zeile_der_sprache():
    text = dialog_anweisung([feld("sprache_2", "Sprache 2")])
    zeile = next(z for z in text.splitlines() if "„Sprache 2“" in z)
    assert "weitere Sprache" in zeile


def test_dialekte_werden_als_dialekt_erklaert():
    assert "Dialekt" in FRAGE_HINWEISE["dialekte"]


def test_konfektion_und_konfektionsgroesse_werden_unterschieden():
    assert "in Buchstaben" in FRAGE_HINWEISE["konfektion"]
    assert "als Zahl" in FRAGE_HINWEISE["konfektionsgroesse"]


def test_kommentar_ist_kurz():
    assert "einem kurzen Satz" in DIALOG_KOMMENTAR
    assert "ein bis zwei" not in DIALOG_KOMMENTAR


def test_kommentar_vermeidet_floskeln_am_anfang():
    for wort in ("Super", "Toll", "Wunderbar"):
        assert f"„{wort}“" in DIALOG_KOMMENTAR


def test_fragen_werden_natuerlich_und_nicht_woertlich_formuliert():
    assert "natürlich" in DIALOG_FRAGEN
    assert "nicht wörtlich" in DIALOG_FRAGEN


NEUE_FELDER = ["anrede", "familienstand", "plz", "land", "nationalitaet", "mobilnummer"]


@pytest.mark.parametrize("feld_id", NEUE_FELDER)
def test_neue_felder_haben_einen_hinweis(feld_id):
    assert feld_id in FRAGE_HINWEISE


def test_nationalitaet_wird_als_staatsangehoerigkeit_erklaert():
    assert "Staatsangehörigkeit" in FRAGE_HINWEISE["nationalitaet"]


def test_land_ist_das_wohnland():
    assert "wohnt" in FRAGE_HINWEISE["land"]


def test_mobilnummer_wird_von_der_telefonnummer_unterschieden():
    assert "Handy" in FRAGE_HINWEISE["mobilnummer"]