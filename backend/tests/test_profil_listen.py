from app.profil import antworten_aus_profil, profil_werte


def test_einfache_texte_werden_gespeichert_und_getrimmt():
    werte = profil_werte({"vorname": " Sarah ", "nachname": "Meier", "wohnort": "Berlin", "faehigkeiten": "Reiten"})
    assert werte == {"vorname": "Sarah", "nachname": "Meier", "wohnort": "Berlin", "faehigkeiten": "Reiten"}


def test_listen_werden_in_eine_spalte_geschrieben():
    werte = profil_werte({"dialekte": ["bayrisch", "kölsch"], "projekt_rubriken": ["shows", "musik"]})
    assert werte == {"dialekte": "bayrisch,kölsch", "projekt_rubriken": "shows,musik"}


def test_doppelte_listenwerte_werden_entfernt():
    assert profil_werte({"dialekte": ["bayrisch", "bayrisch", "platt"]}) == {"dialekte": "bayrisch,platt"}


def test_listen_werden_beim_lesen_wieder_zur_liste():
    zeile = {"dialekte": "bayrisch,kölsch", "projekt_rubriken": "shows", "vorname": "Sarah", "wohnort": "Berlin"}
    assert antworten_aus_profil(zeile) == {
        "dialekte": ["bayrisch", "kölsch"],
        "projekt_rubriken": ["shows"],
        "vorname": "Sarah",
        "wohnort": "Berlin",
    }


def test_leere_spalten_werden_beim_lesen_ignoriert():
    zeile = {"dialekte": None, "vorname": None, "faehigkeiten": ""}
    assert antworten_aus_profil(zeile) == {}