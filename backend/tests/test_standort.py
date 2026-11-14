from app.standort import standort_fehler, standort_runden


def test_gueltige_koordinaten():
    assert standort_fehler(52.52, 13.405, 20) is None


def test_genauigkeit_ist_optional():
    assert standort_fehler(52.52, 13.405) is None
    assert standort_fehler(52.52, 13.405, None) is None


def test_breite_zu_gross():
    assert standort_fehler(90.1, 13.4) is not None


def test_breite_zu_klein():
    assert standort_fehler(-90.1, 13.4) is not None


def test_laenge_zu_gross():
    assert standort_fehler(52.5, 180.1) is not None


def test_laenge_zu_klein():
    assert standort_fehler(52.5, -180.1) is not None


def test_grenzwerte_sind_erlaubt():
    assert standort_fehler(90, 180) is None
    assert standort_fehler(-90, -180) is None


def test_nan_ist_ungueltig():
    assert standort_fehler(float("nan"), 13.4) is not None


def test_unendlich_ist_ungueltig():
    assert standort_fehler(52.5, float("inf")) is not None


def test_text_ist_ungueltig():
    assert standort_fehler("abc", 13.4) is not None


def test_wahrheitswert_ist_keine_zahl():
    assert standort_fehler(True, 13.4) is not None


def test_negative_genauigkeit_ist_ungueltig():
    assert standort_fehler(52.5, 13.4, -1) is not None


def test_runden_auf_drei_nachkommastellen():
    assert standort_runden(52.520008, 13.404954) == (52.52, 13.405)