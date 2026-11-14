from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.fotos import MAX_ANZAHL

JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 20

client = TestClient(main.app)


@pytest.fixture
def umgebung(monkeypatch, tmp_path):
    ordner = tmp_path / "fotos"
    ordner.mkdir()
    zustand = SimpleNamespace(
        gespeichert=[],
        geloescht=[],
        loesch_ergebnis=None,
        ordner=ordner,
    )

    def speichern(token, dateiname, art, groesse):
        zustand.gespeichert.append((token, dateiname, art, groesse))
        return 7

    def loeschen(token, id_fotos):
        zustand.geloescht.append((token, id_fotos))
        return zustand.loesch_ergebnis

    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: {"gesperrt_at": None})
    monkeypatch.setattr(main, "ist_session_gesperrt", lambda sitzung: False)
    monkeypatch.setattr(main, "foto_anzahl", lambda token: 0)
    monkeypatch.setattr(main, "foto_speichern", speichern)
    monkeypatch.setattr(main, "foto_loeschen", loeschen)
    monkeypatch.setattr(main.settings, "foto_ordner", ordner)
    return zustand


def hochladen(inhalt, name="foto.jpg"):
    return client.post(
        "/sessions/abc/fotos",
        files={"datei": (name, inhalt, "application/octet-stream")},
    )


def test_gueltiges_foto_wird_unveraendert_gespeichert(umgebung):
    antwort = hochladen(JPEG)
    assert antwort.status_code == 200
    assert antwort.json() == {"status": "ok", "anzahl": 1, "id": 7}
    dateien = list(umgebung.ordner.iterdir())
    assert len(dateien) == 1
    assert dateien[0].suffix == ".jpg"
    assert dateien[0].read_bytes() == JPEG
    token, dateiname, art, groesse = umgebung.gespeichert[0]
    assert (token, art, groesse) == ("abc", "jpeg", len(JPEG))
    assert dateiname == dateien[0].name


def test_dateiname_des_nutzers_wird_nicht_verwendet(umgebung):
    antwort = hochladen(JPEG, name="../../boese.jpg")
    assert antwort.status_code == 200
    dateien = list(umgebung.ordner.iterdir())
    assert len(dateien) == 1
    assert "boese" not in dateien[0].name


def test_text_wird_abgelehnt(umgebung):
    antwort = hochladen(b"das ist kein Bild", name="foto.jpg")
    assert antwort.status_code == 400
    assert umgebung.gespeichert == []
    assert list(umgebung.ordner.iterdir()) == []


def test_leere_datei_wird_abgelehnt(umgebung):
    antwort = hochladen(b"")
    assert antwort.status_code == 400
    assert umgebung.gespeichert == []


def test_zu_viele_fotos_werden_abgelehnt(umgebung, monkeypatch):
    monkeypatch.setattr(main, "foto_anzahl", lambda token: MAX_ANZAHL)
    antwort = hochladen(JPEG)
    assert antwort.status_code == 400
    assert umgebung.gespeichert == []
    assert list(umgebung.ordner.iterdir()) == []


def test_unbekannte_session_gibt_404(umgebung, monkeypatch):
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: None)
    antwort = hochladen(JPEG)
    assert antwort.status_code == 404
    assert umgebung.gespeichert == []


def test_gesperrte_session_gibt_403(umgebung, monkeypatch):
    monkeypatch.setattr(main, "ist_session_gesperrt", lambda sitzung: True)
    antwort = hochladen(JPEG)
    assert antwort.status_code == 403
    assert umgebung.gespeichert == []


def test_foto_loeschen_entfernt_die_datei(umgebung):
    (umgebung.ordner / "abc.jpg").write_bytes(JPEG)
    umgebung.loesch_ergebnis = "abc.jpg"
    antwort = client.delete("/sessions/abc/fotos/5")
    assert antwort.status_code == 200
    assert not (umgebung.ordner / "abc.jpg").exists()
    assert umgebung.geloescht == [("abc", 5)]


def test_unbekanntes_foto_gibt_404(umgebung):
    (umgebung.ordner / "abc.jpg").write_bytes(JPEG)
    umgebung.loesch_ergebnis = None
    antwort = client.delete("/sessions/abc/fotos/5")
    assert antwort.status_code == 404
    assert (umgebung.ordner / "abc.jpg").exists()


def test_loeschen_unbekannte_session_gibt_404(umgebung, monkeypatch):
    monkeypatch.setattr(main, "sitzung_zeile_laden", lambda token: None)
    antwort = client.delete("/sessions/abc/fotos/5")
    assert antwort.status_code == 404
    assert umgebung.geloescht == []


def test_loeschen_gesperrte_session_gibt_403(umgebung, monkeypatch):
    monkeypatch.setattr(main, "ist_session_gesperrt", lambda sitzung: True)
    antwort = client.delete("/sessions/abc/fotos/5")
    assert antwort.status_code == 403
    assert umgebung.geloescht == []


def test_loeschen_verlaesst_den_foto_ordner_nicht(umgebung):
    geheim = umgebung.ordner.parent / "geheim.txt"
    geheim.write_text("nicht loeschen")
    umgebung.loesch_ergebnis = "../geheim.txt"
    antwort = client.delete("/sessions/abc/fotos/5")
    assert antwort.status_code == 200
    assert geheim.exists()