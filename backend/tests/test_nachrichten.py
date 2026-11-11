from app.nachrichten import nachricht_fehler, verlauf_fuer_modell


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


def test_verlauf_ordnet_rollen_und_inhalt_zu():
    zeilen = [("user", "Hallo"), ("assistant", "Hi")]
    assert verlauf_fuer_modell(zeilen, 100) == [
        {"role": "user", "content": "Hallo"},
        {"role": "assistant", "content": "Hi"},
    ]


def test_verlauf_leer():
    assert verlauf_fuer_modell([], 100) == []


def test_verlauf_alles_passt_bleibt_komplett():
    zeilen = [("user", "aaaa"), ("assistant", "bbbb")]
    assert len(verlauf_fuer_modell(zeilen, 8)) == 2


def test_verlauf_verwirft_aelteste_bei_ueberschreitung():
    zeilen = [("user", "aaaa"), ("assistant", "bbbb"), ("user", "cc")]
    assert verlauf_fuer_modell(zeilen, 6) == [
        {"role": "assistant", "content": "bbbb"},
        {"role": "user", "content": "cc"},
    ]


def test_verlauf_behaelt_letzte_nachricht_auch_wenn_zu_lang():
    zeilen = [("user", "x" * 50)]
    assert verlauf_fuer_modell(zeilen, 10) == [{"role": "user", "content": "x" * 50}]