from app.regeln import ist_gueltige_anmeldung


def test_selbst_ist_gueltig():
    assert ist_gueltige_anmeldung("selbst") is True


def test_kind_ist_gueltig():
    assert ist_gueltige_anmeldung("kind") is True


def test_unbekannter_wert_ist_ungueltig():
    assert ist_gueltige_anmeldung("xyz") is False


def test_andere_ist_gueltig():
    assert ist_gueltige_anmeldung("andere") is True


def test_leere_zeichenfolge_ist_ungueltig():
    assert ist_gueltige_anmeldung("") is False
