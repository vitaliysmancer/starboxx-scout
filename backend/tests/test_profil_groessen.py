from decimal import Decimal

from app.profil import antworten_aus_profil, profil_werte


def test_konfektion_wird_id_spalte():
    assert profil_werte({"konfektion": "4"}) == {"id_konfektion": 4}


def test_konfektionsgroesse_wird_id_spalte():
    assert profil_werte({"konfektionsgroesse": "17"}) == {"id_konfektionsgroesse": 17}


def test_schuhgroesse_halbe_groesse_bleibt():
    assert profil_werte({"schuhgroesse": 42.5}) == {"schuhgroesse": 42.5}


def test_brustumfang_bleibt_zahl():
    assert profil_werte({"brustumfang": 95}) == {"brustumfang": 95}


def test_konfektion_zurueck_zu_text():
    zeile = {"id_konfektion": 4, "id_konfektionsgroesse": 17}
    assert antworten_aus_profil(zeile) == {"konfektion": "4", "konfektionsgroesse": "17"}


def test_schuhgroesse_aus_db_wird_float():
    ergebnis = antworten_aus_profil({"schuhgroesse": Decimal("42.5")})
    assert ergebnis == {"schuhgroesse": 42.5}
    assert isinstance(ergebnis["schuhgroesse"], float)


def test_brustumfang_zurueck():
    assert antworten_aus_profil({"brustumfang": 95}) == {"brustumfang": 95}