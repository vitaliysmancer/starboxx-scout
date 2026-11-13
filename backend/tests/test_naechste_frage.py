from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_naechste_frage_ohne_uebersprungen():
    antwort = client.post("/dialog/naechste-frage", json={})
    assert antwort.status_code == 200
    assert antwort.json()["field_id"]


def test_naechste_frage_ueberspringt_uebergebene_felder():
    erste = client.post("/dialog/naechste-frage", json={}).json()["field_id"]
    antwort = client.post("/dialog/naechste-frage", json={"uebersprungen": [erste]})
    assert antwort.status_code == 200
    assert antwort.json()["field_id"] != erste