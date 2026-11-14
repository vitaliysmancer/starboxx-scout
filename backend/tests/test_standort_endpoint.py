from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import app.main as main

client = TestClient(main.app)


@pytest.fixture
def umgebung(monkeypatch):
    zustand = SimpleNamespace(gespeichert=[], geloescht=[])

    def speichern(token, breite, laenge, genauigkeit):
        zustand.gespeichert.append((token, breite, laenge, genauigkeit))
        return True

    def loeschen(token):
        zustand.geloescht.append(token)
        return True

    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: {"gesperrt_at": None})
    monkeypatch.setattr(main, "ist_session_gesperrt", lambda sitzung: False)
    monkeypatch.setattr(main, "standort_speichern", speichern)
    monkeypatch.setattr(main, "standort_loeschen", loeschen)
    return zustand


def senden(daten):
    return client.post("/sessions/abc/standort", json=daten)


def test_standort_wird_gerundet_gespeichert(umgebung):
    antwort = senden(
        {"breitengrad": 52.520008, "laengengrad": 13.404954, "genauigkeit_m": 20.4}
    )
    assert antwort.status_code == 200
    assert umgebung.gespeichert == [("abc", 52.52, 13.405, 20)]


def test_genauigkeit_darf_fehlen(umgebung):
    antwort = senden({"breitengrad": 52.52, "laengengrad": 13.405})
    assert antwort.status_code == 200
    assert umgebung.gespeichert == [("abc", 52.52, 13.405, None)]


def test_ungueltiger_breitengrad_gibt_400(umgebung):
    antwort = senden({"breitengrad": 95, "laengengrad": 13.405})
    assert antwort.status_code == 400
    assert umgebung.gespeichert == []


def test_unbekannte_session_gibt_404(umgebung, monkeypatch):
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: None)
    antwort = senden({"breitengrad": 52.52, "laengengrad": 13.405})
    assert antwort.status_code == 404
    assert umgebung.gespeichert == []


def test_gesperrte_session_gibt_403(umgebung, monkeypatch):
    monkeypatch.setattr(main, "ist_session_gesperrt", lambda sitzung: True)
    antwort = senden({"breitengrad": 52.52, "laengengrad": 13.405})
    assert antwort.status_code == 403
    assert umgebung.gespeichert == []


def test_standort_entfernen(umgebung):
    antwort = client.delete("/sessions/abc/standort")
    assert antwort.status_code == 200
    assert umgebung.geloescht == ["abc"]


def test_entfernen_unbekannte_session_gibt_404(umgebung, monkeypatch):
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: None)
    antwort = client.delete("/sessions/abc/standort")
    assert antwort.status_code == 404
    assert umgebung.geloescht == []


def test_entfernen_gesperrte_session_gibt_403(umgebung, monkeypatch):
    monkeypatch.setattr(main, "ist_session_gesperrt", lambda sitzung: True)
    antwort = client.delete("/sessions/abc/standort")
    assert antwort.status_code == 403
    assert umgebung.geloescht == []