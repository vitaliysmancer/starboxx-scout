from app.mehrfach import (
    antworten_aus_mehrfach,
    aussehen_keys,
    social_media_antwort,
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
    zeilen = [(10, 2), (82, 3)]
    assert sprachen_antworten(zeilen) == {
        "sprache_1": "10",
        "sprachkenntnis_1": "2",
        "sprache_2": "82",
        "sprachkenntnis_2": "3",
    }


def test_sprachen_antworten_ohne_level():
    assert sprachen_antworten([(82, None)]) == {"sprache_1": "82"}


def test_sprachen_antworten_leer():
    assert sprachen_antworten([]) == {}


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
    assert sprachen_zeilen(antworten) == [(82, 3), (10, 2)]


def test_sprachen_zeilen_nur_erste_sprache():
    assert sprachen_zeilen({"sprache_1": "82", "sprachkenntnis_1": "3"}) == [(82, 3)]


def test_sprachen_zeilen_ohne_level():
    assert sprachen_zeilen({"sprache_1": "82"}) == [(82, None)]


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
    daten = {"sprachen": [(10, 2), (82, 3)]}
    assert antworten_aus_mehrfach(daten) == {
        "sprache_1": "10",
        "sprachkenntnis_1": "2",
        "sprache_2": "82",
        "sprachkenntnis_2": "3",
    }


def test_antworten_aus_mehrfach_social_media():
    daten = {"social_media": [("Instagram", "max_test")]}
    assert antworten_aus_mehrfach(daten) == {
        "social_media": [{"plattform": "Instagram", "profilname": "max_test"}]
    }