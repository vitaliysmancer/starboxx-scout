import re

from app.optionen import OPTIONEN, optionen_formatieren, optionen_quelle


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
        {"id": 1, "label": "Deutsch"},
        {"id": 2, "label": "Englisch"},
    ]


def test_formatieren_wandelt_zahlen_in_text():
    assert optionen_formatieren([(1, 36)]) == [{"id": 1, "label": "36"}]


def test_formatieren_leer():
    assert optionen_formatieren([]) == []