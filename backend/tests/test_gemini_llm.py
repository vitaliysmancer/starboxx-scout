import pytest

from app.gemini import GeminiLLM
from app.kosten import kosten
from app.llm import BudgetFehler, LLMFehler

VERLAUF = [{"role": "user", "content": "Hallo"}]
ANTWORT = {
    "candidates": [{"content": {"parts": [{"text": "Hallo!"}]}}],
    "usageMetadata": {"promptTokenCount": 10, "totalTokenCount": 18},
}


def baue(sende, summe=0.0, limit=8.0):
    gespeichert = []
    llm = GeminiLLM(
        api_key="geheim",
        modell="test-modell",
        summe_laden=lambda: summe,
        nutzung_speichern=lambda *werte: gespeichert.append(werte),
        sende=sende,
        budget_limit=limit,
    )
    return llm, gespeichert


def test_gibt_den_antworttext_zurueck():
    llm, _ = baue(lambda url, header, body: ANTWORT)
    assert llm.antwort_erzeugen(VERLAUF) == "Hallo!"


def test_sendet_schluessel_modell_und_verlauf():
    gesehen = {}

    def sende(url, header, body):
        gesehen["url"] = url
        gesehen["header"] = header
        gesehen["body"] = body
        return ANTWORT

    llm, _ = baue(sende)
    llm.antwort_erzeugen(VERLAUF)
    assert "test-modell" in gesehen["url"]
    assert gesehen["header"]["x-goog-api-key"] == "geheim"
    assert gesehen["body"]["contents"][0]["parts"] == [{"text": "Hallo"}]


def test_speichert_die_nutzung():
    llm, gespeichert = baue(lambda url, header, body: ANTWORT)
    llm.antwort_erzeugen(VERLAUF)
    assert gespeichert == [("test-modell", 10, 8, kosten(10, 8))]


def test_budget_aufgebraucht_ruft_gemini_nicht_auf():
    aufrufe = []

    def sende(url, header, body):
        aufrufe.append(1)
        return ANTWORT

    llm, _ = baue(sende, summe=8.0)
    with pytest.raises(BudgetFehler):
        llm.antwort_erzeugen(VERLAUF)
    assert aufrufe == []


def test_budgetfehler_ist_ein_llmfehler():
    assert issubclass(BudgetFehler, LLMFehler)


def test_leerer_verlauf_ist_fehler():
    llm, _ = baue(lambda url, header, body: ANTWORT)
    with pytest.raises(ValueError):
        llm.antwort_erzeugen([])


def test_fehler_beim_senden_speichert_nichts():
    def sende(url, header, body):
        raise LLMFehler("Netzwerk")

    llm, gespeichert = baue(sende)
    with pytest.raises(LLMFehler):
        llm.antwort_erzeugen(VERLAUF)
    assert gespeichert == []


def test_antwort_ohne_text_wird_trotzdem_abgerechnet():
    leer = {
        "candidates": [{"content": {"parts": []}}],
        "usageMetadata": {"promptTokenCount": 4, "totalTokenCount": 9},
    }
    llm, gespeichert = baue(lambda url, header, body: leer)
    with pytest.raises(LLMFehler):
        llm.antwort_erzeugen(VERLAUF)
    assert gespeichert == [("test-modell", 4, 5, kosten(4, 5))]


def test_systemanweisung_kommt_in_den_body():
    gesehen = {}

    def sende(url, header, body):
        gesehen["body"] = body
        return ANTWORT

    llm, _ = baue(sende)
    llm.antwort_erzeugen(VERLAUF, "Sei freundlich.")
    assert gesehen["body"]["system_instruction"] == {
        "parts": [{"text": "Sei freundlich."}]
    }


def test_ohne_systemanweisung_kein_feld_im_body():
    gesehen = {}

    def sende(url, header, body):
        gesehen["body"] = body
        return ANTWORT

    llm, _ = baue(sende)
    llm.antwort_erzeugen(VERLAUF)
    assert "system_instruction" not in gesehen["body"]