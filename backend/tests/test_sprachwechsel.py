from app.mehrfach import antwort_uebernehmen


def test_neue_sprache_wird_gesetzt():
    assert antwort_uebernehmen({}, "sprache_1", 5) == {"sprache_1": "5"}


def test_sprachwechsel_loescht_alten_level():
    alt = {"sprache_1": "5", "sprachkenntnis_1": "3"}
    assert antwort_uebernehmen(alt, "sprache_1", 7) == {"sprache_1": "7"}


def test_gleiche_sprache_behaelt_level():
    alt = {"sprache_1": "5", "sprachkenntnis_1": "3"}
    assert antwort_uebernehmen(alt, "sprache_1", "5") == {
        "sprache_1": "5",
        "sprachkenntnis_1": "3",
    }


def test_wechsel_in_slot_1_beruehrt_slot_2_nicht():
    alt = {
        "sprache_1": "5",
        "sprachkenntnis_1": "3",
        "sprache_2": "6",
        "sprachkenntnis_2": "2",
    }
    assert antwort_uebernehmen(alt, "sprache_1", 7) == {
        "sprache_1": "7",
        "sprache_2": "6",
        "sprachkenntnis_2": "2",
    }


def test_level_setzen_aendert_sprache_nicht():
    alt = {"sprache_1": "5"}
    assert antwort_uebernehmen(alt, "sprachkenntnis_1", 4) == {
        "sprache_1": "5",
        "sprachkenntnis_1": "4",
    }


def test_eingabe_wird_nicht_veraendert():
    alt = {"sprache_1": "5", "sprachkenntnis_1": "3"}
    antwort_uebernehmen(alt, "sprache_1", 7)
    assert alt == {"sprache_1": "5", "sprachkenntnis_1": "3"}