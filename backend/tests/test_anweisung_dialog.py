from app.anweisung import dialog_anweisung

HAARFARBE = {"field_id": "haarfarbe", "label_de": "Haarfarbe"}
TELEFON = {"field_id": "telefonnummer", "label_de": "Telefonnummer"}


def test_offene_angaben_stehen_in_anfuehrungszeichen_und_in_reihenfolge():
    text = dialog_anweisung([HAARFARBE, TELEFON])
    assert text.index("„Haarfarbe“") < text.index("„Telefonnummer“")


def test_hoechstens_zwei_fragen_und_keine_auswahl_aufzaehlen():
    text = dialog_anweisung([HAARFARBE]).lower()
    assert "höchstens zwei fragen" in text
    assert "keine auswahlmöglichkeiten" in text


def test_kommentar_ohne_versprechen():
    text = dialog_anweisung([HAARFARBE]).lower()
    assert "keine versprechen" in text
    assert "erfinde keine fakten" in text


def test_erkannte_angaben_werden_genannt():
    text = dialog_anweisung([TELEFON], erkannt=["Körpergröße: 180 cm"])
    assert "- Körpergröße: 180 cm" in text


def test_abgelehnte_angaben_werden_genannt_und_neu_erfragt():
    text = dialog_anweisung([TELEFON], abgelehnt=["Telefonnummer: Bitte eine gültige Telefonnummer angeben."])
    assert "- Telefonnummer: Bitte eine gültige Telefonnummer angeben." in text
    assert "noch einmal zu nennen" in text


def test_freiwillige_angabe_wird_gekennzeichnet():
    text = dialog_anweisung([HAARFARBE, TELEFON], optional_ids={"telefonnummer"})
    assert "„Telefonnummer“ (freiwillig)" in text
    assert "„Haarfarbe“ (freiwillig)" not in text


def test_anfang_begruesst_und_kommentiert_nicht():
    text = dialog_anweisung([HAARFARBE], anfang=True)
    assert "begrüße sie herzlich" in text.lower()
    assert "persönlich auf die nachricht" not in text


def test_ohne_offene_angaben_gibt_es_den_abschied():
    text = dialog_anweisung([])
    assert "Alle Angaben sind vollständig" in text
    assert "Offene Angaben" not in text