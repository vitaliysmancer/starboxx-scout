from app.regeln import ist_gesperrt


def test_noch_nichts_bekannt():
    assert ist_gesperrt({}) is False


def test_selbst_erwachsen():
    antworten = {"anmeldung_fuer": "selbst", "person_ab_18": True}
    assert ist_gesperrt(antworten) is False


def test_selbst_minderjaehrig_zustimmung_noch_offen():
    antworten = {"anmeldung_fuer": "selbst", "person_ab_18": False}
    assert ist_gesperrt(antworten) is False


def test_selbst_minderjaehrig_mit_zustimmung():
    antworten = {
        "anmeldung_fuer": "selbst",
        "person_ab_18": False,
        "zustimmung_eltern_at": True,
    }
    assert ist_gesperrt(antworten) is False


def test_selbst_minderjaehrig_ohne_zustimmung():
    antworten = {
        "anmeldung_fuer": "selbst",
        "person_ab_18": False,
        "zustimmung_eltern_at": False,
    }
    assert ist_gesperrt(antworten) is True


def test_kind_aber_erwachsen():
    antworten = {"anmeldung_fuer": "kind", "person_ab_18": True}
    assert ist_gesperrt(antworten) is True


def test_kind_minderjaehrig():
    antworten = {"anmeldung_fuer": "kind", "person_ab_18": False}
    assert ist_gesperrt(antworten) is False