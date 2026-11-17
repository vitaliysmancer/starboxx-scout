from app.nachrichten import nachricht_fehler


def test_nachricht_user_ist_gueltig():
    assert nachricht_fehler("user", "Hallo") is None


def test_nachricht_assistant_ist_gueltig():
    assert nachricht_fehler("assistant", "Guten Tag") is None


def test_nachricht_unbekannte_rolle():
    assert nachricht_fehler("system", "Hallo") is not None


def test_nachricht_leer():
    assert nachricht_fehler("user", "") is not None


def test_nachricht_nur_leerzeichen():
    assert nachricht_fehler("user", "   ") is not None


def test_nachricht_genau_max_laenge_ist_gueltig():
    assert nachricht_fehler("user", "x" * 4000) is None


def test_nachricht_zu_lang():
    assert nachricht_fehler("user", "x" * 4001) is not None


def test_nachricht_kein_text():
    assert nachricht_fehler("user", None) is not None
    assert nachricht_fehler("user", 123) is not None