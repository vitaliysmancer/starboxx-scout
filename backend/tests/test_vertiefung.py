import json
from datetime import date

import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.anweisung import DIALOG_ENDE, dialog_anweisung
from app.dialog import dialog_fields
from app.dialog_schritt import schritt_ausfuehren, status_bauen
from app.llm import MockLLM
from app.schema import load_schema
from app.vertiefung import (
    ERWEITERBAR,
    NACHRICHTEN_MAX,
    erweiterbare_felder,
    vertiefung_themen,
    zusammenfuehren,
)

HEUTE = date(2026, 11, 27)
TOKEN = "t1"

SCHEMA_FELDER = dialog_fields(load_schema())


def ids(felder):
    return [f["field_id"] for f in felder]


# ---------- Zusammenführen ----------


def test_nachrichtenlimit_ist_100():
    assert NACHRICHTEN_MAX == 100


def test_erweiterbar_sind_texte_und_listen():
    assert set(ERWEITERBAR) == {
        "faehigkeiten", "sportarten", "musikalische_faehigkeiten", "schauspielausbildung",
        "vita", "bemerkungen", "dialekte", "projekt_rubriken",
    }


@pytest.mark.parametrize(
    "feld_id, alt, neu, erwartet",
    [
        ("faehigkeiten", "Reiten", "Klavier", "Reiten, Klavier"),
        ("sportarten", "Tennis, Reiten", "Judo", "Tennis, Reiten, Judo"),
        ("vita", "Statist in einer Serie.", "Werbespot für Auto.", "Statist in einer Serie. Werbespot für Auto."),
        ("bemerkungen", "Flexibel.", "Habe einen Führerschein.", "Flexibel. Habe einen Führerschein."),
    ],
)
def test_text_wird_angehaengt(feld_id, alt, neu, erwartet):
    assert zusammenfuehren(feld_id, alt, neu) == erwartet


@pytest.mark.parametrize("neu", ["Reiten", "reiten", "  Reiten  "])
def test_bereits_vorhandener_text_wird_nicht_doppelt_angehaengt(neu):
    assert zusammenfuehren("faehigkeiten", "Reiten, Klavier", neu) == "Reiten, Klavier"


def test_liste_wird_ergaenzt_ohne_doppelte():
    assert zusammenfuehren("dialekte", ["bayrisch"], ["platt", "bayrisch"]) == ["bayrisch", "platt"]


def test_liste_ohne_neues_bleibt_gleich():
    assert zusammenfuehren("projekt_rubriken", ["shows"], ["shows"]) == ["shows"]


# ---------- Welche Felder erweitert werden dürfen ----------


def felder_fuer(taetigkeit):
    antworten = {"taetigkeit": taetigkeit}
    return ids(erweiterbare_felder(SCHEMA_FELDER, antworten))


def test_familie_darf_keine_sportarten_und_keine_vita_erweitern():
    felder = felder_fuer(["16"])
    assert "sportarten" not in felder
    assert "vita" not in felder
    assert "bemerkungen" in felder


def test_saenger_darf_musik_erweitern():
    assert "musikalische_faehigkeiten" in felder_fuer(["10"])


def test_schauspieler_darf_ausbildung_sport_und_vita_erweitern():
    felder = felder_fuer(["5"])
    assert {"schauspielausbildung", "sportarten", "vita"} <= set(felder)


def test_allgemeine_felder_sind_immer_erweiterbar():
    felder = felder_fuer(["18"])
    assert {"faehigkeiten", "dialekte", "projekt_rubriken", "bemerkungen"} <= set(felder)


def test_erweiterbare_felder_stehen_in_schema_reihenfolge():
    felder = felder_fuer(["5", "10"])
    positionen = [ids(SCHEMA_FELDER).index(f) for f in felder]
    assert positionen == sorted(positionen)


# ---------- Themen für die Frage ----------

K = {"field_id": "faehigkeiten", "label_de": "Besondere Fähigkeiten", "type": "text", "required": False, "max_length": 40}
S = {"field_id": "sportarten", "label_de": "Sportarten", "type": "text", "required": False, "max_length": 300}
V = {"field_id": "vita", "label_de": "Vita", "type": "text", "required": False, "max_length": 1000}
B = {"field_id": "bemerkungen", "label_de": "Sonstige Bemerkungen", "type": "text", "required": False, "max_length": 500}
D = {
    "field_id": "dialekte",
    "label_de": "Dialekte",
    "type": "multi_choice",
    "required": False,
    "options": [{"value": "bayrisch", "label_de": "bayrisch"}, {"value": "platt", "label_de": "platt"}],
}
G = {"field_id": "gewicht", "label_de": "Gewicht (kg)", "type": "integer", "required": True, "min": 5, "max": 300}
KLEIN = [G, K, S, V, B, D]
# Optionale Angaben werden zuerst gefragt; erst wenn alles beantwortet oder übersprungen ist, beginnt die Vertiefung
UEBERSPRUNGEN = ["faehigkeiten", "sportarten", "vita", "bemerkungen", "dialekte"]


def test_themen_nennen_zuerst_noch_nicht_beantwortete_felder():
    antworten = {"gewicht": 70, "faehigkeiten": "Reiten"}
    themen = vertiefung_themen(KLEIN, antworten, uebersprungen=["sportarten"], runde=0, anzahl=2)
    assert [f["field_id"] for f, _ in themen] == ["sportarten", "vita"]


def test_themen_zeigen_den_bisherigen_wert():
    antworten = {"gewicht": 70, "faehigkeiten": "Reiten", "dialekte": ["bayrisch", "platt"]}
    themen = dict((f["field_id"], bisher) for f, bisher in vertiefung_themen(KLEIN, antworten, [], 0, anzahl=10))
    assert themen["faehigkeiten"] == "Reiten"
    assert themen["dialekte"] == "bayrisch, platt"
    assert themen["sportarten"] == ""


def test_themen_wechseln_mit_der_runde():
    antworten = {"gewicht": 70}
    erste = [f["field_id"] for f, _ in vertiefung_themen(KLEIN, antworten, [], runde=0, anzahl=2)]
    zweite = [f["field_id"] for f, _ in vertiefung_themen(KLEIN, antworten, [], runde=1, anzahl=2)]
    assert erste != zweite


def test_themen_hoechstens_anzahl():
    assert len(vertiefung_themen(KLEIN, {"gewicht": 70}, [], 0, anzahl=2)) == 2


def test_themen_leer_wenn_nichts_erweiterbar_ist():
    assert vertiefung_themen([G], {"gewicht": 70}, [], 0) == []


# ---------- Gesprächsschritt in der Vertiefung ----------


class Speicher:
    def __init__(self):
        self.gespeichert = {}

    def __call__(self, feld_id, wert):
        self.gespeichert[feld_id] = wert
        return {"status": "ok"}


def schritt(nachricht, llm, antworten, felder=KLEIN, speicher=None, **optionen):
    speicher = speicher if speicher is not None else Speicher()
    ergebnis = schritt_ausfuehren(nachricht, felder, antworten, UEBERSPRUNGEN, HEUTE, llm, speicher, **optionen)
    return ergebnis, speicher


VOLL = {"gewicht": 70, "faehigkeiten": "Reiten", "dialekte": ["bayrisch"]}


def test_in_der_vertiefung_wird_text_angehaengt_und_liste_ergaenzt():
    llm = MockLLM([json.dumps({"faehigkeiten": "Klavier", "dialekte": ["platt"]}), "Gern."])
    ergebnis, speicher = schritt("Ich spiele auch Klavier und spreche Platt", llm, VOLL)
    assert speicher.gespeichert == {"faehigkeiten": "Reiten, Klavier", "dialekte": ["bayrisch", "platt"]}
    assert ergebnis["erkannt"] == {"faehigkeiten": "Klavier", "dialekte": ["platt"]}
    assert ergebnis["vertiefung"] is True


def test_in_der_vertiefung_kennt_die_extraktion_die_bisherigen_werte():
    llm = MockLLM(["{}", "x"])
    schritt("Noch etwas", llm, VOLL)
    anweisung = llm.anweisungen[0]
    assert "faehigkeiten" in anweisung
    assert "Reiten" in anweisung
    assert "nur neue Angaben" in anweisung


def test_bereits_gespeicherte_angabe_wird_nicht_nochmal_gespeichert():
    llm = MockLLM([json.dumps({"faehigkeiten": "Reiten"}), "Ja."])
    ergebnis, speicher = schritt("Reiten kann ich", llm, VOLL)
    assert speicher.gespeichert == {}
    assert ergebnis["erkannt"] == {}


def test_ohne_vertiefung_wird_beantwortetes_nicht_ueberschrieben():
    # Gewicht fehlt noch: das Gespräch ist noch nicht in der Vertiefung
    llm = MockLLM([json.dumps({"faehigkeiten": "Klavier"}), "x"])
    ergebnis, speicher = schritt("Klavier", llm, {"faehigkeiten": "Reiten"})
    assert speicher.gespeichert == {}
    assert ergebnis["vertiefung"] is False


def test_vertiefung_frage_nennt_themen_und_beenden():
    llm = MockLLM(["{}", "Noch etwas?"])
    schritt("Nein", llm, VOLL)
    anweisung = llm.anweisungen[1]
    assert "Beenden" in anweisung
    assert "Besondere Fähigkeiten" in anweisung
    assert "Reiten" in anweisung


def test_anfang_ist_nie_die_vertiefung_ohne_antworten():
    llm = MockLLM(["Willkommen"])
    ergebnis, _ = schritt("Hallo", llm, {}, anfang=True)
    assert ergebnis["vertiefung"] is False


# ---------- Anweisung ----------


def test_anweisung_ohne_themen_verweist_auf_beenden():
    text = dialog_anweisung([])
    assert "Alle Angaben sind vollständig" in text
    assert "Beenden" in text
    assert DIALOG_ENDE in text


def test_anweisung_mit_themen_nennt_label_und_bisherigen_wert():
    text = dialog_anweisung([], vertiefung_themen=[(K, "Reiten"), (S, "")])
    assert "„Besondere Fähigkeiten“" in text
    assert "Reiten" in text
    assert "„Sportarten“" in text
    assert "Beenden" in text


def test_anweisung_mit_offenen_fragen_ignoriert_themen():
    text = dialog_anweisung([G], vertiefung_themen=[(K, "Reiten")])
    assert "„Gewicht (kg)“" in text
    assert "Besondere Fähigkeiten" not in text


# ---------- Status ----------


def test_status_vertiefung_wenn_nichts_offen_und_nicht_beendet():
    status = status_bauen([G], {"gewicht": 70}, [], HEUTE)
    assert status["fertig"] is True
    assert status["vertiefung"] is True
    assert status["beendet"] is False


def test_status_beendet():
    status = status_bauen([G], {"gewicht": 70}, [], HEUTE, beendet=True)
    assert status["beendet"] is True
    assert status["vertiefung"] is False


def test_status_mit_offenen_fragen_ist_keine_vertiefung():
    status = status_bauen([G], {}, [], HEUTE)
    assert status["vertiefung"] is False
    assert status["beendet"] is False


# ---------- Endpunkte ----------


class Fake:
    def __init__(self):
        self.sitzung = {
            "anmeldung_fuer": "selbst",
            "zustimmung_eltern_at": None,
            "gesperrt_at": None,
            "completed_at": None,
        }
        self.profil = {"gewicht": 70}
        self.nachrichten = []
        self.beendet = False


@pytest.fixture
def fake(monkeypatch):
    f = Fake()

    def sitzung_laden(token):
        if token != TOKEN:
            return None
        daten = dict(f.sitzung)
        if f.beendet:
            daten["completed_at"] = "2026-11-27"
        return daten

    def profil_speichern(token, werte):
        f.profil.update(werte)
        return True

    def beenden_setzen(token):
        f.beendet = True
        return True

    monkeypatch.setattr(main, "dialog_fields", lambda schema: [G, K, S, V, B, D])
    monkeypatch.setattr(main, "sitzung_zeile_laden", sitzung_laden)
    monkeypatch.setattr(main, "profil_zeile_laden", lambda token: dict(f.profil) if token == TOKEN else None)
    monkeypatch.setattr(main, "mehrfach_laden", lambda token: {})
    monkeypatch.setattr(main, "uebersprungen_laden", lambda token: list(UEBERSPRUNGEN))
    monkeypatch.setattr(main, "profil_speichern", profil_speichern)
    monkeypatch.setattr(main, "nachricht_speichern", lambda token, rolle, inhalt: f.nachrichten.append((rolle, inhalt)) or True)
    monkeypatch.setattr(main, "nachrichten_laden", lambda token: list(f.nachrichten))
    monkeypatch.setattr(main, "bezeichnungen_laden", lambda felder: {})
    monkeypatch.setattr(main, "beenden_setzen", beenden_setzen)
    return f


@pytest.fixture
def client():
    return TestClient(main.app)


def ki(monkeypatch, antworten=None):
    mock = MockLLM(antworten)
    monkeypatch.setattr(main, "llm", mock)
    return mock


def senden(client, inhalt="Hallo", token=TOKEN):
    return client.post(f"/sessions/{token}/messages", json={"inhalt": inhalt})


def test_status_meldet_vertiefung(fake, client):
    daten = client.get(f"/sessions/{TOKEN}/status").json()
    assert daten["fertig"] is True
    assert daten["vertiefung"] is True
    assert daten["beendet"] is False


def test_beenden_setzt_die_sitzung_auf_beendet(fake, client):
    antwort = client.post(f"/sessions/{TOKEN}/beenden")
    assert antwort.status_code == 200
    assert antwort.json() == {"beendet": True}
    assert fake.beendet is True


def test_beenden_ist_wiederholbar(fake, client):
    client.post(f"/sessions/{TOKEN}/beenden")
    assert client.post(f"/sessions/{TOKEN}/beenden").status_code == 200


def test_beenden_geht_nicht_mit_offenen_pflichtangaben(fake, client):
    fake.profil = {}
    antwort = client.post(f"/sessions/{TOKEN}/beenden")
    assert antwort.status_code == 400
    assert fake.beendet is False


def test_beenden_unbekannte_session_ist_404(fake, client):
    assert client.post("/sessions/gibtsnicht/beenden").status_code == 404


def test_beenden_gesperrte_session_ist_403(fake, client):
    fake.sitzung["gesperrt_at"] = "2026-11-27"
    assert client.post(f"/sessions/{TOKEN}/beenden").status_code == 403


def test_status_nach_dem_beenden(fake, client):
    client.post(f"/sessions/{TOKEN}/beenden")
    daten = client.get(f"/sessions/{TOKEN}/status").json()
    assert daten["beendet"] is True
    assert daten["vertiefung"] is False


def test_nach_dem_beenden_nimmt_der_chat_nichts_mehr_an(fake, client, monkeypatch):
    ki(monkeypatch)
    client.post(f"/sessions/{TOKEN}/beenden")
    assert senden(client).status_code == 409


def test_fortsetzen_meldet_vertiefung_und_beendet(fake, client):
    daten = client.get(f"/sessions/{TOKEN}/fortsetzen").json()
    assert daten["fertig"] is True
    assert daten["vertiefung"] is True
    assert daten["beendet"] is False
    client.post(f"/sessions/{TOKEN}/beenden")
    daten = client.get(f"/sessions/{TOKEN}/fortsetzen").json()
    assert daten["beendet"] is True
    assert daten["vertiefung"] is False


def test_chat_in_der_vertiefung_haengt_text_an(fake, client, monkeypatch):
    fake.profil.update({"faehigkeiten": "Reiten"})
    ki(monkeypatch, [json.dumps({"faehigkeiten": "Klavier"}), "Gern!"])
    daten = senden(client, "Ich spiele Klavier").json()
    assert fake.profil["faehigkeiten"] == "Reiten, Klavier"
    assert daten["vertiefung"] is True
    assert daten["erkannt"] == {"faehigkeiten": "Klavier"}


def test_zu_langer_text_wird_abgelehnt_und_alter_wert_bleibt(fake, client, monkeypatch):
    fake.profil.update({"faehigkeiten": "x" * 35})
    ki(monkeypatch, [json.dumps({"faehigkeiten": "Klavier und Gesang"}), "Zu lang."])
    daten = senden(client, "Klavier und Gesang").json()
    assert fake.profil["faehigkeiten"] == "x" * 35
    assert "faehigkeiten" in daten["abgelehnt"]


def test_limit_99_nachrichten_gehen_noch(fake, client, monkeypatch):
    ki(monkeypatch, ["{}", "ok"])
    fake.nachrichten = [("user", "x"), ("assistant", "y")] * 99
    assert senden(client).status_code == 200


def test_limit_100_nachrichten_sind_zu_viel(fake, client, monkeypatch):
    ki(monkeypatch)
    fake.nachrichten = [("user", "x"), ("assistant", "y")] * 100
    antwort = senden(client)
    assert antwort.status_code == 429
    assert "Beenden" in antwort.json()["detail"]