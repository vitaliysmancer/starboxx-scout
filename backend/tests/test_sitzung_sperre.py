from datetime import datetime

from app.sitzung import ist_session_gesperrt


def test_ohne_zeitpunkt_nicht_gesperrt():
    assert ist_session_gesperrt({"gesperrt_at": None}) is False


def test_mit_zeitpunkt_gesperrt():
    assert ist_session_gesperrt({"gesperrt_at": datetime(2026, 11, 12)}) is True


def test_fehlender_schluessel_nicht_gesperrt():
    assert ist_session_gesperrt({}) is False


def test_keine_sitzung_nicht_gesperrt():
    assert ist_session_gesperrt(None) is False