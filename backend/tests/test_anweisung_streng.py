from app.anweisung import systemanweisung_bauen

FELD = {"field_id": "telefonnummer", "label_de": "Telefonnummer"}


def test_hallo_und_weiter_sind_als_signale_erklaert():
    text = systemanweisung_bauen(FELD)
    assert "„Hallo“" in text
    assert "„Weiter“" in text
    assert "keine Antworten" in text


def test_aktuelle_angabe_steht_in_anfuehrungszeichen():
    text = systemanweisung_bauen(FELD)
    assert "„Telefonnummer“" in text


def test_nur_diese_angabe_andere_nicht_erwaehnen():
    text = systemanweisung_bauen(FELD).lower()
    assert "ausschließlich danach" in text
    assert "keine andere angabe" in text


def test_signale_sind_auch_zum_schluss_erklaert():
    text = systemanweisung_bauen(None)
    assert "„Weiter“" in text