from app.anweisung import dialog_anweisung

WOHNORT = {"field_id": "wohnort", "label_de": "Wohnort"}
STRASSE = {"field_id": "strasse_hausnummer", "label_de": "Straße und Hausnummer"}


def test_beim_wohnort_wird_der_standort_knopf_erwaehnt():
    text = dialog_anweisung([WOHNORT])
    assert "Standort verwenden" in text


def test_bei_der_strasse_wird_der_standort_knopf_erwaehnt():
    text = dialog_anweisung([STRASSE])
    assert "Standort verwenden" in text


def test_ohne_wohnort_und_strasse_kein_standort_hinweis():
    assert "Standort verwenden" not in dialog_anweisung([{"field_id": "haarfarbe", "label_de": "Haarfarbe"}])