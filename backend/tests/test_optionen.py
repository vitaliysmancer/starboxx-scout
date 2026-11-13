import re

from app.optionen import (
    OPTIONEN,
    liste_fuer_quelle,
    ohne_platzhalter,
    optionen_formatieren,
    optionen_quelle,
)


def test_quelle_sprachen():
    assert optionen_quelle("sprachen") == ("id_sprache", "sprache_de")


def test_quelle_konfektionsgroessen():
    assert optionen_quelle("konfektionsgroessen") == (
        "id_konfektionsgroesse",
        "konfektionsgroesse",
    )


def test_quelle_unbekannt_ist_none():
    assert optionen_quelle("gibt-es-nicht") is None


def test_alle_namen_sind_sichere_bezeichner():
    for tabelle, spalte in OPTIONEN.values():
        assert re.fullmatch(r"[a-z_]+", tabelle)
        assert re.fullmatch(r"[a-z_]+", spalte)


def test_formatieren_macht_id_und_label():
    zeilen = [(1, "Deutsch"), (2, "Englisch")]
    assert optionen_formatieren(zeilen) == [
        {"id": "1", "label": "Deutsch"},
        {"id": "2", "label": "Englisch"},
    ]


def test_formatieren_wandelt_zahlen_in_text():
    assert optionen_formatieren([(1, 36)]) == [{"id": "1", "label": "36"}]


def test_formatieren_leer():
    assert optionen_formatieren([]) == []


def test_formatieren_entfernt_leerzeichen_am_rand():
    assert optionen_formatieren([(1, " Bitte wählen ")]) == [
        {"id": "1", "label": "Bitte wählen"}
    ]


def test_platzhalter_bitte_waehlen_wird_entfernt():
    optionen = [{"id": 1, "label": "Bitte wählen"}, {"id": 15, "label": "deutsch"}]
    assert ohne_platzhalter(optionen) == [{"id": 15, "label": "deutsch"}]


def test_platzhalter_strich_wird_entfernt():
    optionen = [{"id": 1, "label": "-"}, {"id": 2, "label": "Grundkenntnisse"}]
    assert ohne_platzhalter(optionen) == [{"id": 2, "label": "Grundkenntnisse"}]


def test_echte_optionen_bleiben_unveraendert():
    optionen = [{"id": 2, "label": "XS"}, {"id": 3, "label": "S"}]
    assert ohne_platzhalter(optionen) == optionen


def test_ohne_platzhalter_leere_liste():
    assert ohne_platzhalter([]) == []


def test_liste_fuer_quelle_sprache():
    assert liste_fuer_quelle("id_sprache") == "sprachen"


def test_liste_fuer_quelle_konfektionsgroesse():
    assert liste_fuer_quelle("id_konfektionsgroesse") == "konfektionsgroessen"


def test_liste_fuer_quelle_unbekannt():
    assert liste_fuer_quelle("id_gibt_es_nicht") is None


def test_liste_fuer_quelle_ohne_angabe():
    assert liste_fuer_quelle(None) is None