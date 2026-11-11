from app.mehrfach import (
    antworten_aus_mehrfach,
    aussehen_keys,
    ist_sprach_platzhalter,
    social_media_antwort,
    social_media_fehler,
    social_media_zeilen,
    sprachen_antworten,
    sprachen_doppelt,
    sprachen_zeilen,
    taetigkeit_antwort,
    taetigkeit_ids,
)


def test_taetigkeit_ids_werden_zu_zahlen():
    assert taetigkeit_ids(["2", "5"]) == [2, 5]


def test_taetigkeit_ids_ohne_duplikate():
    assert taetigkeit_ids(["2", "2", "5"]) == [2, 5]


def test_taetigkeit_ids_leer():
    assert taetigkeit_ids([]) == []


def test_aussehen_keys_ohne_duplikate():
    assert aussehen_keys(["typ_a", "typ_b", "typ_a"]) == ["typ_a", "typ_b"]


def test_taetigkeit_antwort():
    assert taetigkeit_antwort([2, 5]) == ["2", "5"]


def test_sprachen_antworten_zwei_sprachen():
    zeilen = [(10, 2, 1), (82, 3, 2)]
    assert sprachen_antworten(zeilen) == {
        "sprache_1": "10",
        "sprachkenntnis_1": "2",
        "sprache_2": "82",
        "sprachkenntnis_2": "3",
    }


def test_sprachen_antworten_ohne_level():
    assert sprachen_antworten([(82, None, 1)]) == {"sprache_1": "82"}


def test_sprachen_antworten_leer():
    assert sprachen_antworten([]) == {}


def test_sprachen_antworten_nutzt_reihenfolge_statt_position():
    assert sprachen_antworten([(15, 5, 2)]) == {
        "sprache_2": "15",
        "sprachkenntnis_2": "5",
    }


def test_sprachen_level_bleibt_bei_seiner_sprache_nach_sortierung_durch_db():
    antworten = {
        "sprache_1": "15",
        "sprachkenntnis_1": "5",
        "sprache_2": "4",
        "sprachkenntnis_2": "2",
    }
    zeilen = sorted(sprachen_zeilen(antworten))
    assert sprachen_antworten(zeilen) == antworten


def test_sprachen_antworten_unabhaengig_von_der_reihenfolge_der_zeilen():
    zeilen = [(4, 2, 2), (15, 5, 1)]
    erwartet = {
        "sprache_1": "15",
        "sprachkenntnis_1": "5",
        "sprache_2": "4",
        "sprachkenntnis_2": "2",
    }
    assert sprachen_antworten(zeilen) == erwartet
    assert sprachen_antworten(list(reversed(zeilen))) == erwartet


def test_social_media_antwort():
    assert social_media_antwort([("Instagram", "max_test")]) == [
        {"plattform": "Instagram", "profilname": "max_test"}
    ]


def test_social_media_antwort_leer():
    assert social_media_antwort([]) == []


def test_sprachen_zeilen_zwei_sprachen():
    antworten = {
        "sprache_1": "82",
        "sprachkenntnis_1": "3",
        "sprache_2": "10",
        "sprachkenntnis_2": "2",
    }
    assert sprachen_zeilen(antworten) == [(82, 3, 1), (10, 2, 2)]


def test_sprachen_zeilen_nur_erste_sprache():
    assert sprachen_zeilen({"sprache_1": "82", "sprachkenntnis_1": "3"}) == [(82, 3, 1)]


def test_sprachen_zeilen_nur_zweite_sprache_behaelt_nummer_2():
    assert sprachen_zeilen({"sprache_2": "15"}) == [(15, None, 2)]


def test_sprachen_zeilen_ohne_level():
    assert sprachen_zeilen({"sprache_1": "82"}) == [(82, None, 1)]


def test_sprachen_zeilen_keine_sprache():
    assert sprachen_zeilen({}) == []


def test_sprachen_doppelt_gleiche_sprache():
    assert sprachen_doppelt({"sprache_1": "82", "sprache_2": "82"}) is True


def test_sprachen_doppelt_verschiedene_sprachen():
    assert sprachen_doppelt({"sprache_1": "82", "sprache_2": "10"}) is False


def test_sprachen_doppelt_nur_eine_sprache():
    assert sprachen_doppelt({"sprache_1": "82"}) is False


def test_social_media_zeilen():
    wert = [
        {"plattform": "Instagram", "profilname": "max_test"},
        {"plattform": "TikTok", "profilname": "maxi_test"},
    ]
    assert social_media_zeilen(wert) == [("Instagram", "max_test"), ("TikTok", "maxi_test")]


def test_social_media_zeilen_leer():
    assert social_media_zeilen([]) == []


def test_antworten_aus_mehrfach_leer():
    assert antworten_aus_mehrfach({}) == {}


def test_antworten_aus_mehrfach_leere_listen():
    daten = {"taetigkeit": [], "aussehen_typ": [], "sprachen": [], "social_media": []}
    assert antworten_aus_mehrfach(daten) == {}


def test_antworten_aus_mehrfach_taetigkeit():
    assert antworten_aus_mehrfach({"taetigkeit": [(2,), (5,)]}) == {"taetigkeit": ["2", "5"]}


def test_antworten_aus_mehrfach_aussehen_typ():
    daten = {"aussehen_typ": [("typ_a",), ("typ_b",)]}
    assert antworten_aus_mehrfach(daten) == {"aussehen_typ": ["typ_a", "typ_b"]}


def test_antworten_aus_mehrfach_sprachen():
    daten = {"sprachen": [(10, 2, 1), (82, 3, 2)]}
    assert antworten_aus_mehrfach(daten) == {
        "sprache_1": "10",
        "sprachkenntnis_1": "2",
        "sprache_2": "82",
        "sprachkenntnis_2": "3",
    }


def test_antworten_aus_mehrfach_sprachen_hoehere_id_zuerst():
    daten = {"sprachen": [(15, 5, 1), (4, 2, 2)]}
    assert antworten_aus_mehrfach(daten) == {
        "sprache_1": "15",
        "sprachkenntnis_1": "5",
        "sprache_2": "4",
        "sprachkenntnis_2": "2",
    }


def test_antworten_aus_mehrfach_social_media():
    daten = {"social_media": [("Instagram", "max_test")]}
    assert antworten_aus_mehrfach(daten) == {
        "social_media": [{"plattform": "Instagram", "profilname": "max_test"}]
    }


def test_sprach_platzhalter_als_text():
    assert ist_sprach_platzhalter("1") is True


def test_sprach_platzhalter_als_zahl():
    assert ist_sprach_platzhalter(1) is True


def test_echte_sprache_ist_kein_platzhalter():
    assert ist_sprach_platzhalter("15") is False


def test_kein_platzhalter_bei_text_und_none():
    assert ist_sprach_platzhalter("abc") is False
    assert ist_sprach_platzhalter(None) is False


def test_social_media_fehler_gueltig():
    wert = [{"plattform": "Instagram", "profilname": "max_test"}]
    assert social_media_fehler(wert) is None


def test_social_media_fehler_leere_liste_ist_erlaubt():
    assert social_media_fehler([]) is None


def test_social_media_fehler_keine_liste():
    assert social_media_fehler("Instagram") is not None
    assert social_media_fehler({"plattform": "Instagram", "profilname": "x"}) is not None


def test_social_media_fehler_eintrag_kein_dict():
    assert social_media_fehler(["Instagram"]) is not None


def test_social_media_fehler_fehlender_profilname():
    assert social_media_fehler([{"plattform": "Instagram"}]) is not None


def test_social_media_fehler_leerer_text():
    wert = [{"plattform": "  ", "profilname": "max_test"}]
    assert social_media_fehler(wert) is not None


def test_social_media_fehler_kein_text():
    wert = [{"plattform": "Instagram", "profilname": 123}]
    assert social_media_fehler(wert) is not None


def test_social_media_fehler_zu_lang():
    wert = [{"plattform": "Instagram", "profilname": "x" * 256}]
    assert social_media_fehler(wert) is not None