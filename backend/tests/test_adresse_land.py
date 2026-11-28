import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.adresse import land_id_finden, vorschlag_aus_antwort

TOKEN = "t1"
LAENDER = [(55, "Deutschland"), (56, "Österreich"), (57, "Schweiz")]

ANTWORT = {
    "address": {
        "road": "Musterstraße",
        "house_number": "5",
        "postcode": "12627",
        "city": "Berlin",
        "country": "Deutschland",
        "country_code": "de",
    }
}


def test_vorschlag_enthaelt_das_land():
    assert vorschlag_aus_antwort(ANTWORT)["land"] == "Deutschland"


def test_vorschlag_ohne_land_hat_kein_land():
    antwort = {"address": {"road": "Musterstraße", "postcode": "12627", "city": "Berlin"}}
    assert vorschlag_aus_antwort(antwort)["land"] is None


@pytest.mark.parametrize("name", ["Deutschland", "deutschland", "  Deutschland "])
def test_land_wird_unabhaengig_von_gross_und_kleinschreibung_gefunden(name):
    assert land_id_finden(name, LAENDER) == "55"


def test_land_id_ist_ein_text():
    assert land_id_finden("Österreich", LAENDER) == "56"


@pytest.mark.parametrize("name", ["Atlantis", "", None])
def test_unbekanntes_land_hat_keine_id(name):
    assert land_id_finden(name, LAENDER) is None


# ---------- Endpunkt ----------


@pytest.fixture
def client(monkeypatch):
    sitzung = {"anmeldung_fuer": "selbst", "zustimmung_eltern_at": None, "gesperrt_at": None, "completed_at": None}
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: dict(sitzung) if token == TOKEN else None)
    return TestClient(main.app)


def anfrage(client):
    return client.post(
        f"/sessions/{TOKEN}/adresse-vorschlag", json={"breitengrad": 52.52, "laengengrad": 13.4}
    )


def test_endpunkt_liefert_die_land_id(client, monkeypatch):
    vorschlag = {"strasse_hausnummer": "Musterstraße 5", "plz": "12627", "ort": "Berlin", "land": "Deutschland"}
    monkeypatch.setattr(main, "adresse_suchen", lambda breite, laenge: dict(vorschlag))
    monkeypatch.setattr(main, "optionen_laden", lambda tabelle, spalte: LAENDER)
    daten = anfrage(client).json()["vorschlag"]
    assert daten["land_id"] == "55"
    assert daten["plz"] == "12627"
    assert daten["land"] == "Deutschland"


def test_endpunkt_unbekanntes_land_hat_keine_id(client, monkeypatch):
    vorschlag = {"strasse_hausnummer": "Musterstraße 5", "plz": None, "ort": "Berlin", "land": "Atlantis"}
    monkeypatch.setattr(main, "adresse_suchen", lambda breite, laenge: dict(vorschlag))
    monkeypatch.setattr(main, "optionen_laden", lambda tabelle, spalte: LAENDER)
    assert anfrage(client).json()["vorschlag"]["land_id"] is None


def test_endpunkt_ohne_land_fragt_die_laenderliste_nicht_ab(client, monkeypatch):
    vorschlag = {"strasse_hausnummer": "Musterstraße 5", "plz": None, "ort": "Berlin", "land": None}
    monkeypatch.setattr(main, "adresse_suchen", lambda breite, laenge: dict(vorschlag))

    def nie(tabelle, spalte):
        raise AssertionError("Länderliste wurde abgefragt")

    monkeypatch.setattr(main, "optionen_laden", nie)
    assert anfrage(client).json()["vorschlag"]["land_id"] is None


def test_endpunkt_ohne_adresse_liefert_null(client, monkeypatch):
    monkeypatch.setattr(main, "adresse_suchen", lambda breite, laenge: None)
    assert anfrage(client).json() == {"vorschlag": None}