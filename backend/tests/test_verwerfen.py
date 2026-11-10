from datetime import date, datetime

from app.sitzung import ist_verworfen

HEUTE = date(2026, 11, 10)
ERWACHSEN = "01.01.2000"
KIND = "01.01.2015"


def test_kind_aber_erwachsene_person_wird_verworfen():
    sitzung = {"anmeldung_fuer": "kind"}
    assert ist_verworfen({}, sitzung, "geburtsdatum", ERWACHSEN, HEUTE) is True


def test_kind_mit_minderjaehriger_person_bleibt():
    sitzung = {"anmeldung_fuer": "kind"}
    assert ist_verworfen({}, sitzung, "geburtsdatum", KIND, HEUTE) is False


def test_selbst_und_erwachsen_bleibt():
    sitzung = {"anmeldung_fuer": "selbst"}
    assert ist_verworfen({}, sitzung, "geburtsdatum", ERWACHSEN, HEUTE) is False


def test_selbst_minderjaehrig_ohne_zustimmung_wartet():
    sitzung = {"anmeldung_fuer": "selbst"}
    assert ist_verworfen({}, sitzung, "geburtsdatum", KIND, HEUTE) is False


def test_selbst_minderjaehrig_mit_zustimmung_bleibt():
    sitzung = {"anmeldung_fuer": "selbst", "zustimmung_eltern_at": datetime(2026, 11, 10, 22, 0)}
    assert ist_verworfen({}, sitzung, "geburtsdatum", KIND, HEUTE) is False


def test_andere_aber_erwachsene_person_wird_verworfen():
    sitzung = {"anmeldung_fuer": "andere"}
    assert ist_verworfen({}, sitzung, "geburtsdatum", ERWACHSEN, HEUTE) is True


def test_ohne_anmeldung_fuer_noch_nichts_zu_pruefen():
    assert ist_verworfen({}, {}, "geburtsdatum", ERWACHSEN, HEUTE) is False


def test_geburtsdatum_schon_im_profil_gilt_auch_bei_anderem_feld():
    profil = {"geburtsdatum": date(2000, 1, 1)}
    sitzung = {"anmeldung_fuer": "kind"}
    assert ist_verworfen(profil, sitzung, "gewicht", 60, HEUTE) is True


def test_anderes_feld_ohne_datum_wird_nicht_verworfen():
    sitzung = {"anmeldung_fuer": "kind"}
    assert ist_verworfen({}, sitzung, "gewicht", 60, HEUTE) is False