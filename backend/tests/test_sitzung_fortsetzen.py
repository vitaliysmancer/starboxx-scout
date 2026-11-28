import pytest
from fastapi.testclient import TestClient

import app.main as main

TOKEN = "t1"
G = {"field_id": "gewicht", "label_de": "Gewicht (kg)", "type": "integer", "required": True, "min": 5, "max": 300}


@pytest.fixture
def sitzung(monkeypatch):
    zustand = {
        "anmeldung_fuer": "selbst",
        "zustimmung_eltern_at": None,
        "gesperrt_at": None,
        "completed_at": None,
        "einwilligung_at": None,
    }

    def laden(token):
        return dict(zustand) if token == TOKEN else None

    monkeypatch.setattr(main, "dialog_fields", lambda schema: [G])
    monkeypatch.setattr(main, "sitzung_zeile_laden", laden)
    monkeypatch.setattr(main, "profil_zeile_laden", lambda token: {} if token == TOKEN else None)
    monkeypatch.setattr(main, "mehrfach_laden", lambda token: {})
    monkeypatch.setattr(main, "uebersprungen_laden", lambda token: [])
    monkeypatch.setattr(main, "bezeichnungen_laden", lambda felder: {})
    return zustand


@pytest.fixture
def client():
    return TestClient(main.app)


def test_status_meldet_fehlende_einwilligung(sitzung, client):
    daten = client.get(f"/sessions/{TOKEN}/status").json()
    assert daten["einwilligung"] is False


def test_status_meldet_erteilte_einwilligung(sitzung, client):
    sitzung["einwilligung_at"] = "2026-11-28 13:00:00"
    daten = client.get(f"/sessions/{TOKEN}/status").json()
    assert daten["einwilligung"] is True


def test_status_einer_unbekannten_session_ist_404(sitzung, client):
    assert client.get("/sessions/gibt-es-nicht/status").status_code == 404