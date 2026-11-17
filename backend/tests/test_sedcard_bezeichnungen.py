import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.llm import MockLLM

TOKEN = "t1"
SPRACHEN = [("5", "Englisch"), ("7", "Französisch")]


@pytest.fixture
def liste(monkeypatch):
    """Ersetzt die Datenbankabfrage der Listen; merkt sich, welche Tabellen gelesen wurden."""
    geladen = []

    def quelle(name):
        return (f"tab_{name}", "spalte") if name == "id_sprache" else None

    def laden(tabelle, spalte):
        geladen.append(tabelle)
        return SPRACHEN

    monkeypatch.setattr(main, "optionen_quelle", quelle)
    monkeypatch.setattr(main, "optionen_laden", laden)
    monkeypatch.setattr(main, "optionen_formatieren", lambda zeilen: [{"id": z[0], "label": z[1]} for z in zeilen])
    monkeypatch.setattr(main, "ohne_platzhalter", lambda eintraege: eintraege)
    return geladen


def test_listen_werte_bekommen_namen_und_jede_tabelle_wird_nur_einmal_gelesen(liste):
    felder = [
        {"field_id": "sprache_1", "options_source": "id_sprache"},
        {"field_id": "sprache_2", "options_source": "id_sprache"},
        {"field_id": "vorname"},
    ]
    ergebnis = main.bezeichnungen_laden(felder)
    assert ergebnis == {
        "sprache_1": {"5": "Englisch", "7": "Französisch"},
        "sprache_2": {"5": "Englisch", "7": "Französisch"},
    }
    assert liste == ["tab_id_sprache"]


def test_felder_mit_namen_im_schema_brauchen_keine_abfrage(liste):
    felder = [{"field_id": "sprachkenntnis_2", "options_source": "id_sprache", "options": [{"value": "2"}]}]
    assert main.bezeichnungen_laden(felder) == {}
    assert liste == []


def test_unbekannte_quelle_wird_uebersprungen(liste):
    assert main.bezeichnungen_laden([{"field_id": "x", "options_source": "gibts_nicht"}]) == {}


def test_status_zeigt_den_sprachnamen_statt_der_nummer(liste, monkeypatch):
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: {"anmeldung_fuer": "selbst", "zustimmung_eltern_at": None, "gesperrt_at": None})
    monkeypatch.setattr(main, "profil_zeile_laden", lambda token: {})
    monkeypatch.setattr(main, "mehrfach_laden", lambda token: {"sprachen": [(5, None, 1)]})
    monkeypatch.setattr(main, "uebersprungen_laden", lambda token: [])
    monkeypatch.setattr(main, "llm", MockLLM())
    daten = TestClient(main.app).get(f"/sessions/{TOKEN}/status").json()
    zeile = next(e for e in daten["sedcard"] if e["field_id"] == "sprache_1")
    assert zeile["werte"] == ["Englisch"]