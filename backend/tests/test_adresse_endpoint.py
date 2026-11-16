import pytest
from fastapi.testclient import TestClient

from app import main
from app.adresse import AdressFehler

URL = "/sessions/abc/adresse-vorschlag"
KOORDINATEN = {"breitengrad": 52.52437, "laengengrad": 13.41053}
VORSCHLAG = {"strasse_hausnummer": "Rosenweg 12", "plz": "12619", "ort": "Berlin"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: {"session_token": token})
    monkeypatch.setattr(main, "ist_session_gesperrt", lambda sitzung: False)
    return TestClient(main.app)


def test_vorschlag_wird_zurueckgegeben(client, monkeypatch):
    gesehen = []

    def suchen(breite, laenge):
        gesehen.append((breite, laenge))
        return VORSCHLAG

    monkeypatch.setattr(main, "adresse_suchen", suchen)
    antwort = client.post(URL, json=KOORDINATEN)
    assert antwort.status_code == 200
    assert antwort.json() == {"vorschlag": VORSCHLAG}
    # genaue Koordinaten gehen an den Adressdienst (nicht gerundet)
    assert gesehen == [(52.52437, 13.41053)]


def test_nichts_gefunden_gibt_vorschlag_null(client, monkeypatch):
    monkeypatch.setattr(main, "adresse_suchen", lambda breite, laenge: None)
    antwort = client.post(URL, json=KOORDINATEN)
    assert antwort.status_code == 200
    assert antwort.json() == {"vorschlag": None}


def test_ungueltige_koordinaten_ergeben_400(client, monkeypatch):
    aufrufe = []
    monkeypatch.setattr(main, "adresse_suchen", lambda b, l: aufrufe.append((b, l)))
    antwort = client.post(URL, json={"breitengrad": 200, "laengengrad": 13.4})
    assert antwort.status_code == 400
    assert aufrufe == []


def test_unbekannte_session_ergibt_404(client, monkeypatch):
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: None)
    antwort = client.post(URL, json=KOORDINATEN)
    assert antwort.status_code == 404


def test_gesperrte_session_ergibt_403(client, monkeypatch):
    monkeypatch.setattr(main, "ist_session_gesperrt", lambda sitzung: True)
    antwort = client.post(URL, json=KOORDINATEN)
    assert antwort.status_code == 403


def test_fehler_des_adressdienstes_ergibt_502(client, monkeypatch):
    def suchen(breite, laenge):
        raise AdressFehler("Adressdienst nicht erreichbar")

    monkeypatch.setattr(main, "adresse_suchen", suchen)
    antwort = client.post(URL, json=KOORDINATEN)
    assert antwort.status_code == 502
    assert antwort.json()["detail"] == "Adressdienst nicht erreichbar"


def test_koordinaten_werden_nicht_gespeichert(client, monkeypatch):
    monkeypatch.setattr(main, "adresse_suchen", lambda breite, laenge: None)
    client.post(URL, json=KOORDINATEN)
    # es gibt weder eine Speicherfunktion noch eine Route fuer Standorte
    assert not hasattr(main, "standort_speichern")
    assert client.post("/sessions/abc/standort", json=KOORDINATEN).status_code in (404, 405)