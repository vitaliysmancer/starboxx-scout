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


def test_im_laufenden_gespraech_keine_erneute_begruessung():
    text = dialog_anweisung([HAARFARBE]).lower()
    assert "begrüße die person nicht noch einmal" in text
    assert "„hallo“" in text


def test_anfang_verbietet_die_begruessung_nicht():
    text = dialog_anweisung([HAARFARBE], anfang=True).lower()
    assert "nicht noch einmal" not in text


def test_taetigkeit_bekommt_einen_hinweis_gegen_verwechslung_mit_dem_beruf():
    taetigkeit = {"field_id": "taetigkeit", "label_de": "Tätigkeit"}
    text = dialog_anweisung([taetigkeit])
    assert "„Tätigkeit“" in text
    assert "nicht ihr aktueller Beruf" in text


def test_beruf_wird_als_aktueller_beruf_erklaert():
    beruf = {"field_id": "beruf", "label_de": "Beruf"}
    assert "aktuellen Beruf" in dialog_anweisung([beruf])


def test_hinweis_und_freiwillig_stehen_zusammen_in_einer_zeile():
    taetigkeit = {"field_id": "taetigkeit", "label_de": "Tätigkeit"}
    text = dialog_anweisung([taetigkeit], optional_ids={"taetigkeit"})
    zeile = next(z for z in text.splitlines() if "„Tätigkeit“" in z)
    assert "(freiwillig)" in zeile
    assert "nicht ihr aktueller Beruf" in zeile


def test_anmeldung_fuer_wird_als_selbst_oder_kind_erklaert():
    anmeldung = {"field_id": "anmeldung_fuer", "label_de": "Anmeldung für"}
    assert "selbst oder ihr Kind" in dialog_anweisung([anmeldung])


def test_taetigkeit_hinweis_nennt_keine_beispiele_zur_auswahl():
    taetigkeit = {"field_id": "taetigkeit", "label_de": "Tätigkeit"}
    text = dialog_anweisung([taetigkeit]).lower()
    assert "schauspiel" not in text
    assert "moderation" not in text


def test_kommentar_ist_konkret_und_ohne_technik():
    text = dialog_anweisung([HAARFARBE]).lower()
    assert "wiederhole nicht in jeder antwort" in text
    assert "erwähne keine datenbank" in text


def test_ueberspringen_wird_als_uebersprungene_angabe_behandelt():
    text = dialog_anweisung([HAARFARBE]).lower()
    assert "„überspringen“" in text
    assert "erfinde kein lob" in text