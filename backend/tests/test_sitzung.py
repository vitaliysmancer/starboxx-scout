from datetime import datetime

from app.sitzung import antworten_aus_sitzung


def test_anmeldung_wird_uebernommen():
    assert antworten_aus_sitzung({"anmeldung_fuer": "kind"}) == {"anmeldung_fuer": "kind"}


def test_zustimmung_zeitpunkt_wird_true():
    zeile = {"zustimmung_eltern_at": datetime(2026, 11, 10, 22, 0)}
    assert antworten_aus_sitzung(zeile) == {"zustimmung_eltern_at": True}


def test_leere_felder_werden_ignoriert():
    zeile = {"anmeldung_fuer": None, "zustimmung_eltern_at": None}
    assert antworten_aus_sitzung(zeile) == {}


def test_andere_spalten_werden_ignoriert():
    zeile = {"id_session": 1, "session_token": "x", "status": "in_progress", "anmeldung_fuer": "selbst"}
    assert antworten_aus_sitzung(zeile) == {"anmeldung_fuer": "selbst"}


def test_leere_zeile():
    assert antworten_aus_sitzung({}) == {}