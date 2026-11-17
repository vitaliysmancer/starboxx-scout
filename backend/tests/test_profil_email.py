from app.profil import antworten_aus_profil, profil_werte


def test_email_kommt_in_die_spalte_email():
    assert profil_werte({"email": "max@example.de"}) == {"email": "max@example.de"}


def test_email_wird_bereinigt_und_klein_geschrieben():
    antworten = {"email": "  Max.Muster@Example.DE "}
    assert profil_werte(antworten) == {"email": "max.muster@example.de"}


def test_email_wird_aus_dem_profil_gelesen():
    zeile = {"id_profil": 1, "email": "max@example.de", "telefonnummer": None}
    assert antworten_aus_profil(zeile) == {"email": "max@example.de"}