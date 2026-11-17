from app.gemini import GeminiLLM
from app.llm import get_llm

VERLAUF = [
    {"role": "user", "content": "Hallo"},
    {"role": "assistant", "content": "Hallo! Wofür möchtest du dich anmelden?"},
    {"role": "user", "content": "Weiter"},
]

ANTWORT = {
    "candidates": [{"content": {"parts": [{"text": "Wie lautet deine Telefonnummer?"}]}}],
    "usageMetadata": {"promptTokenCount": 10, "totalTokenCount": 20},
}


def gemini_bauen(**optionen):
    gesendet = []

    def sende(url, header, body):
        gesendet.append(body)
        return ANTWORT

    llm = GeminiLLM(
        "schluessel", "modell", lambda: 0.0, lambda *args: None, sende=sende, **optionen
    )
    return llm, gesendet


def test_ohne_begrenzung_geht_der_ganze_verlauf_an_gemini():
    llm, gesendet = gemini_bauen()
    llm.antwort_erzeugen(VERLAUF)
    assert len(gesendet[0]["contents"]) == 3


def test_mit_begrenzung_geht_nur_die_letzte_nachricht_an_gemini():
    llm, gesendet = gemini_bauen(max_nachrichten=1)
    llm.antwort_erzeugen(VERLAUF)
    assert gesendet[0]["contents"] == [{"role": "user", "parts": [{"text": "Weiter"}]}]


def test_get_llm_begrenzt_den_verlauf_fuer_gemini():
    llm = get_llm("gemini", "schluessel", "modell")
    assert llm.max_nachrichten == 1