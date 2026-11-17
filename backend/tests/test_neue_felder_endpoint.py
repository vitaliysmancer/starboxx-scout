import pytest
from fastapi.testclient import TestClient

import app.main as main

TOKEN = "t1"


@pytest.fixture
def gespeichert(monkeypatch):
    liste = []
    sitzung = {"anmeldung_fuer": "selbst", "zustimmung_eltern_at": None, "gesperrt_at": None}
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: dict(sitzung))
    monkeypatch.setattr(main, "profil_zeile_laden", lambda token: {})
    monkeypatch.setattr(main, "ist_verworfen", lambda *args: False)
    monkeypatch.setattr(main, "profil_speichern", lambda token, werte: liste.append(werte) or True)
    return liste


def senden(feld_id, wert):
    return TestClient(main.app).post(f"/sessions/{TOKEN}/antworten", json={"field_id": feld_id, "wert": wert})


@pytest.mark.parametrize(
    "feld_id, wert, erwartet",
    [
        ("vorname", "Sarah", {"vorname": "Sarah"}),
        ("nachname", "Meier", {"nachname": "Meier"}),
        ("wohnort", "Berlin", {"wohnort": "Berlin"}),
        ("faehigkeiten", "Reiten, Klavier", {"faehigkeiten": "Reiten, Klavier"}),
        ("dialekte", ["bayrisch", "kölsch"], {"dialekte": "bayrisch,kölsch"}),
        ("projekt_rubriken", ["shows", "musik"], {"projekt_rubriken": "shows,musik"}),
    ],
)
def test_neue_felder_werden_gespeichert(gespeichert, feld_id, wert, erwartet):
    antwort = senden(feld_id, wert)
    assert antwort.status_code == 200
    assert antwort.json() == {"status": "ok"}
    assert gespeichert == [erwartet]


def test_zu_langer_name_ist_400(gespeichert):
    assert senden("vorname", "x" * 101).status_code == 400
    assert gespeichert == []


def test_unbekannter_dialekt_ist_400(gespeichert):
    assert senden("dialekte", ["gibt_es_nicht"]).status_code == 400
    assert gespeichert == []