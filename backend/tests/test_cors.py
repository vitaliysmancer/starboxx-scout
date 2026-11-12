from app.cors import origins_aus_text


def test_trennt_an_kommas():
    assert origins_aus_text("http://a.de,http://b.de") == ["http://a.de", "http://b.de"]


def test_entfernt_leerzeichen():
    assert origins_aus_text(" http://a.de , http://b.de ") == ["http://a.de", "http://b.de"]


def test_ignoriert_leere_eintraege():
    assert origins_aus_text("http://a.de,,http://b.de,") == ["http://a.de", "http://b.de"]


def test_leerer_text_ist_leere_liste():
    assert origins_aus_text("") == []


def test_schraegstrich_am_ende_wird_entfernt():
    assert origins_aus_text("http://a.de/") == ["http://a.de"]