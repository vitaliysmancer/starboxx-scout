from datetime import date

from app.profil import profil_werte


def test_textfelder_werden_uebernommen():
    antworten = {"strasse_hausnummer": "Musterweg 1", "telefonnummer": "0170 1234567"}
    assert profil_werte(antworten) == {
        "strasse_hausnummer": "Musterweg 1",
        "telefonnummer": "0170 1234567",
    }


def test_zahlen_bleiben_zahlen():
    antworten = {"koerpergroesse": 170, "gewicht": 60}
    assert profil_werte(antworten) == {"koerpergroesse": 170, "gewicht": 60}


def test_auswahlfelder_werden_zu_id_spalten():
    antworten = {"haarfarbe": "2", "haarlaenge": "3", "augenfarbe": "4"}
    assert profil_werte(antworten) == {
        "id_haarfarbe": 2,
        "id_haarlaenge": 3,
        "id_augenfarbe": 4,
    }


def test_geburtsdatum_wird_zu_date():
    assert profil_werte({"geburtsdatum": "01.02.2000"}) == {"geburtsdatum": date(2000, 2, 1)}


def test_beruf_wird_beruf_freitext():
    assert profil_werte({"beruf": "Fotograf"}) == {"beruf_freitext": "Fotograf"}


def test_felder_ohne_profil_spalte_werden_ignoriert():
    antworten = {
        "anmeldung_fuer": "selbst",
        "taetigkeit": ["5"],
        "social_media": [],
        "telefonnummer": "0170 1234567",
    }
    assert profil_werte(antworten) == {"telefonnummer": "0170 1234567"}


def test_leere_antworten():
    assert profil_werte({}) == {}