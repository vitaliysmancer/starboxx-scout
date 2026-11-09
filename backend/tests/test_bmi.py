from app.regeln import berechne_bmi, bmi_warnung


def test_bmi_normalfall():
    assert round(berechne_bmi(170, 60), 1) == 20.8


def test_bmi_beispiel_aus_portal():
    assert berechne_bmi(100, 300) == 300


def test_keine_warnung_bei_normalem_bmi():
    assert bmi_warnung({"koerpergroesse": 170, "gewicht": 60}) is False


def test_warnung_genau_bei_bmi_50():
    assert bmi_warnung({"koerpergroesse": 100, "gewicht": 50}) is True


def test_keine_warnung_knapp_unter_50():
    assert bmi_warnung({"koerpergroesse": 100, "gewicht": 49}) is False


def test_warnung_beispiel_aus_portal():
    assert bmi_warnung({"koerpergroesse": 100, "gewicht": 300}) is True


def test_keine_warnung_ohne_gewicht():
    assert bmi_warnung({"koerpergroesse": 170}) is False


def test_keine_warnung_ohne_angaben():
    assert bmi_warnung({}) is False