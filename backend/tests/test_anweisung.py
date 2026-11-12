from app.anweisung import systemanweisung_bauen

FELD = {"field_id": "haarfarbe", "label_de": "Welche Haarfarbe hast du?"}


def test_rolle_und_regeln_sind_immer_dabei():
    text = systemanweisung_bauen(FELD).lower()
    assert "starboxx" in text
    assert "keine ratschläge" in text


def test_aktuelle_frage_steht_in_der_anweisung():
    assert "Welche Haarfarbe hast du?" in systemanweisung_bauen(FELD)


def test_ohne_label_wird_field_id_genommen():
    assert "haarfarbe" in systemanweisung_bauen({"field_id": "haarfarbe"})


def test_optionale_frage_darf_uebersprungen_werden():
    assert "überspringen" in systemanweisung_bauen(FELD, optional=True).lower()


def test_pflichtfrage_darf_nicht_uebersprungen_werden():
    assert "überspringen" not in systemanweisung_bauen(FELD).lower()


def test_ohne_frage_verabschiedet_sich_die_ki():
    text = systemanweisung_bauen(None).lower()
    assert "verabschiede" in text
    assert "haarfarbe" not in text