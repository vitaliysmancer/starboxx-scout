from datetime import date

from app.profil import antworten_aus_profil


def test_textfelder_zurueck():
    zeile = {"strasse_hausnummer": "Musterweg 1", "telefonnummer": "0170 1234567"}
    assert antworten_aus_profil(zeile) == {
        "strasse_hausnummer": "Musterweg 1",
        "telefonnummer": "0170 1234567",
    }


def test_zahlen_bleiben_zahlen():
    zeile = {"koerpergroesse": 170, "gewicht": 60}
    assert antworten_aus_profil(zeile) == {"koerpergroesse": 170, "gewicht": 60}


def test_id_spalten_werden_zu_text():
    zeile = {"id_haarfarbe": 2, "id_haarlaenge": 3, "id_augenfarbe": 4}
    assert antworten_aus_profil(zeile) == {
        "haarfarbe": "2",
        "haarlaenge": "3",
        "augenfarbe": "4",
    }


def test_datum_wird_text():
    assert antworten_aus_profil({"geburtsdatum": date(2000, 2, 1)}) == {
        "geburtsdatum": "01.02.2000"
    }


def test_beruf_freitext_wird_beruf():
    assert antworten_aus_profil({"beruf_freitext": "Fotograf"}) == {"beruf": "Fotograf"}


def test_leere_spalten_werden_ignoriert():
    zeile = {"gewicht": None, "telefonnummer": "0170 1234567"}
    assert antworten_aus_profil(zeile) == {"telefonnummer": "0170 1234567"}


def test_unbekannte_spalten_werden_ignoriert():
    zeile = {"id_profil": 1, "id_session": 5, "gewicht": 60}
    assert antworten_aus_profil(zeile) == {"gewicht": 60}


def test_leere_zeile():
    assert antworten_aus_profil({}) == {}