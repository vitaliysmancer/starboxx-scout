from app.gemini import GeminiLLM
from app.llm import MockLLM

ANTWORT = {
    "candidates": [{"content": {"parts": [{"text": "{}"}]}}],
    "usageMetadata": {"promptTokenCount": 1, "totalTokenCount": 2},
}


def gemini_bauen():
    gesendet = []

    def sende(url, header, body):
        gesendet.append(body)
        return ANTWORT

    llm = GeminiLLM("schluessel", "modell", lambda: 0.0, lambda *args: None, sende=sende)
    return llm, gesendet


VERLAUF = [{"role": "user", "content": "Ich wiege 70 kg"}]


def test_json_modus_setzt_den_antworttyp():
    llm, gesendet = gemini_bauen()
    llm.antwort_erzeugen(VERLAUF, "Anweisung", als_json=True)
    assert gesendet[0]["generationConfig"]["responseMimeType"] == "application/json"


def test_ohne_json_modus_keine_festlegung_des_antworttyps():
    llm, gesendet = gemini_bauen()
    llm.antwort_erzeugen(VERLAUF, "Anweisung")
    assert "responseMimeType" not in gesendet[0]["generationConfig"]


def test_json_modus_behaelt_anweisung_und_token_grenze():
    llm, gesendet = gemini_bauen()
    llm.antwort_erzeugen(VERLAUF, "Anweisung", als_json=True)
    assert gesendet[0]["system_instruction"] == {"parts": [{"text": "Anweisung"}]}
    assert gesendet[0]["generationConfig"]["maxOutputTokens"] == 1024


def test_mock_merkt_sich_den_json_modus():
    mock = MockLLM(["a", "b"])
    mock.antwort_erzeugen(VERLAUF, "x", als_json=True)
    mock.antwort_erzeugen(VERLAUF, "y")
    assert mock.json_modi == [True, False]