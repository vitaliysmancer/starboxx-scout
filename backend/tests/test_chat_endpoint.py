import json

import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.llm import MockLLM

TOKEN = "t1"


class Fake:
    def __init__(self):
        self.sitzung = {"anmeldung_fuer": "selbst", "zustimmung_eltern_at": None, "gesperrt_at": None}
        self.profil = {}
        self.nachrichten = []
        self.gesperrt = False


@pytest.fixture
def fake(monkeypatch):
    f = Fake()

    def sitzung_laden(token):
        return dict(f.sitzung) if token == TOKEN else None

    def profil_speichern(token, werte):
        f.profil.update(werte)
        return True

    def nachricht_speichern(token, rolle, inhalt):
        f.nachrichten.append((rolle, inhalt))
        return True

    def sperre_setzen(token):
        f.gesperrt = True
        return True

    monkeypatch.setattr(main, "sitzung_zeile_laden", sitzung_laden)
    monkeypatch.setattr(main, "profil_zeile_laden", lambda token: dict(f.profil) if token == TOKEN else None)
    monkeypatch.setattr(main, "mehrfach_laden", lambda token: {})
    monkeypatch.setattr(main, "uebersprungen_laden", lambda token: [])
    monkeypatch.setattr(main, "profil_speichern", profil_speichern)
    monkeypatch.setattr(main, "profil_loeschen", lambda token: True)
    monkeypatch.setattr(main, "sperre_setzen", sperre_setzen)
    monkeypatch.setattr(main, "nachricht_speichern", nachricht_speichern)
    monkeypatch.setattr(main, "nachrichten_laden", lambda token: list(f.nachrichten))
    monkeypatch.setattr(main, "bezeichnungen_laden", lambda felder: {})
    return f


def ki(monkeypatch, antworten=None, ausfall=False):
    mock = MockLLM(antworten, ausfall=ausfall)
    monkeypatch.setattr(main, "llm", mock)
    return mock


@pytest.fixture
def client():
    return TestClient(main.app)


def senden(client, inhalt="Hallo", modus=None, token=TOKEN):
    daten = {"inhalt": inhalt}
    if modus:
        daten["modus"] = modus
    return client.post(f"/sessions/{token}/messages", json=daten)


# ---------- Text: Angaben lesen ----------


def test_text_liest_mehrere_angaben_und_speichert_sie(fake, client, monkeypatch):
    ki(monkeypatch, [json.dumps({"koerpergroesse": 180, "gewicht": 70}), "Schön, danke!"])
    antwort = senden(client, "Ich bin 1,80 m groß und wiege 70 kg")
    assert antwort.status_code == 200
    daten = antwort.json()
    assert daten["antwort"] == "Schön, danke!"
    assert fake.profil == {"koerpergroesse": 180, "gewicht": 70}
    assert daten["erkannt"] == {"koerpergroesse": 180, "gewicht": 70}
    assert daten["abgelehnt"] == {}
    assert daten["fortschritt"] > 0
    labels = [e["label"] for e in daten["sedcard"]]
    assert "Körpergröße" in labels and "Gewicht" in labels


def test_text_speichert_beide_nachrichten(fake, client, monkeypatch):
    ki(monkeypatch, ["{}", "Antwort"])
    senden(client, "Hallo, ich bin Sarah")
    assert fake.nachrichten == [("user", "Hallo, ich bin Sarah"), ("assistant", "Antwort")]


def test_text_nennt_hoechstens_zwei_fragen_mit_beschreibung(fake, client, monkeypatch):
    ki(monkeypatch, ["{}", "Antwort"])
    fragen = senden(client, "Hallo").json()["fragen"]
    assert 1 <= len(fragen) <= 2
    for frage in fragen:
        assert {"field_id", "label", "typ", "optionen", "optionen_quelle", "optional", "ueberspringbar"} <= set(frage)


def test_text_ungueltiger_wert_wird_abgelehnt_und_nicht_gespeichert(fake, client, monkeypatch):
    ki(monkeypatch, [json.dumps({"gewicht": 700}), "Bitte nochmal"])
    daten = senden(client, "Ich wiege 700 kg").json()
    assert fake.profil == {}
    assert daten["abgelehnt"] == {"gewicht": "Der Wert darf höchstens 300 sein."}
    assert daten["erkannt"] == {}


def test_text_regel_verwerfen_sperrt_die_sitzung(fake, client, monkeypatch):
    ki(monkeypatch, [json.dumps({"geburtsdatum": "01.01.2015"}), "x"])
    monkeypatch.setattr(main, "ist_verworfen", lambda *args: True)
    antwort = senden(client, "Ich bin am 01.01.2015 geboren")
    assert antwort.status_code == 200
    assert antwort.json() == {"fertig": False, "gesperrt": True}
    assert fake.gesperrt is True


# ---------- Anfang und Auswahl ----------


def test_anfang_begruesst_ohne_lesen_und_speichert_nur_die_antwort(fake, client, monkeypatch):
    fake.sitzung["anmeldung_fuer"] = None
    mock = ki(monkeypatch, ["Willkommen!"])
    daten = senden(client, "Hallo", modus="anfang").json()
    assert mock.json_modi == [False]
    assert fake.nachrichten == [("assistant", "Willkommen!")]
    assert daten["fragen"][0]["field_id"] == "anmeldung_fuer"
    assert daten["fragen"][0]["optionen"]
    assert daten["fortschritt"] == 0


def test_auswahl_liest_nicht_und_speichert_beide_nachrichten(fake, client, monkeypatch):
    mock = ki(monkeypatch, ["Gut gewählt!"])
    daten = senden(client, "Haarfarbe: braun", modus="auswahl").json()
    assert mock.json_modi == [False]
    assert daten["antwort"] == "Gut gewählt!"
    assert fake.nachrichten == [("user", "Haarfarbe: braun"), ("assistant", "Gut gewählt!")]


def test_unbekannter_modus_ist_422(fake, client, monkeypatch):
    ki(monkeypatch)
    assert senden(client, "Hallo", modus="quatsch").status_code == 422


# ---------- Fehlerfälle ----------


def test_unbekannte_session_ist_404(fake, client, monkeypatch):
    ki(monkeypatch)
    assert senden(client, "Hallo", token="gibtsnicht").status_code == 404


def test_leere_nachricht_ist_400(fake, client, monkeypatch):
    ki(monkeypatch)
    assert senden(client, "   ").status_code == 400


def test_gesperrte_session_ist_403(fake, client, monkeypatch):
    ki(monkeypatch)
    fake.sitzung["gesperrt_at"] = "2026-11-17"
    assert senden(client, "Hallo").status_code == 403


def test_ki_ausfall_ist_502(fake, client, monkeypatch):
    ki(monkeypatch, ausfall=True)
    assert senden(client, "Hallo").status_code == 502


# ---------- Status ----------


def test_status_liefert_karte_fortschritt_und_fragen(fake, client):
    fake.profil = {"gewicht": 70}
    daten = client.get(f"/sessions/{TOKEN}/status").json()
    assert daten["fertig"] is False
    assert daten["fortschritt"] > 0
    assert [e["label"] for e in daten["sedcard"]] == ["Gewicht"]
    assert 1 <= len(daten["fragen"]) <= 2


def test_status_unbekannte_session_ist_404(fake, client):
    assert client.get("/sessions/gibtsnicht/status").status_code == 404


def test_status_gesperrt(fake, client):
    fake.sitzung["gesperrt_at"] = "2026-11-17"
    assert client.get(f"/sessions/{TOKEN}/status").json() == {"fertig": False, "gesperrt": True}


# ---------- bestehender Endpunkt bleibt gleich ----------


def test_antworten_speichert_weiter_einzelne_felder(fake, client):
    antwort = client.post(f"/sessions/{TOKEN}/antworten", json={"field_id": "haarfarbe", "wert": "4"})
    assert antwort.status_code == 200
    assert antwort.json() == {"status": "ok"}
    assert fake.profil == {"id_haarfarbe": 4}


def test_antworten_lehnt_ungueltige_werte_mit_400_ab(fake, client):
    antwort = client.post(f"/sessions/{TOKEN}/antworten", json={"field_id": "gewicht", "wert": 700})
    assert antwort.status_code == 400


# ---------- Hinweise ----------


def test_status_meldet_bmi_hinweis(fake, client):
    fake.profil = {"koerpergroesse": 150, "gewicht": 120}
    assert client.get(f"/sessions/{TOKEN}/status").json()["hinweise"] == ["bmi_pruefen"]


def test_status_ohne_auffaelligen_bmi_hat_keine_hinweise(fake, client):
    fake.profil = {"koerpergroesse": 175, "gewicht": 70}
    assert client.get(f"/sessions/{TOKEN}/status").json()["hinweise"] == []


def test_nachricht_meldet_bmi_hinweis(fake, client, monkeypatch):
    ki(monkeypatch, [json.dumps({"koerpergroesse": 150, "gewicht": 120}), "x"])
    assert senden(client, "150 cm, 120 kg").json()["hinweise"] == ["bmi_pruefen"]