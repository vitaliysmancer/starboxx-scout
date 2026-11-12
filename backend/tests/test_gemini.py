import pytest

from app.gemini import antwort_text, nutzung_aus_antwort, verlauf_zu_contents
from app.llm import LLMFehler

ANTWORT = {
    "candidates": [
        {"content": {"parts": [{"text": "Hallo!"}]}, "finishReason": "STOP"}
    ],
    "usageMetadata": {
        "promptTokenCount": 10,
        "candidatesTokenCount": 5,
        "thoughtsTokenCount": 3,
        "totalTokenCount": 18,
    },
}


def test_rollen_werden_umbenannt():
    verlauf = [
        {"role": "user", "content": "Hallo"},
        {"role": "assistant", "content": "Hi"},
        {"role": "user", "content": "Ok"},
    ]
    contents = verlauf_zu_contents(verlauf)
    assert [c["role"] for c in contents] == ["user", "model", "user"]
    assert contents[1]["parts"] == [{"text": "Hi"}]


def test_verlauf_beginnt_immer_mit_user():
    verlauf = [
        {"role": "assistant", "content": "Hi"},
        {"role": "user", "content": "Hallo"},
    ]
    contents = verlauf_zu_contents(verlauf)
    assert len(contents) == 1
    assert contents[0]["role"] == "user"


def test_gleiche_rollen_hintereinander_werden_zusammengefasst():
    verlauf = [
        {"role": "user", "content": "A"},
        {"role": "user", "content": "B"},
    ]
    contents = verlauf_zu_contents(verlauf)
    assert len(contents) == 1
    assert contents[0]["parts"] == [{"text": "A\nB"}]


def test_verlauf_ohne_user_ist_fehler():
    with pytest.raises(ValueError):
        verlauf_zu_contents([{"role": "assistant", "content": "Hi"}])


def test_antwort_text_wird_gelesen():
    assert antwort_text(ANTWORT) == "Hallo!"


def test_antwort_text_mehrere_teile_werden_verbunden():
    antwort = {"candidates": [{"content": {"parts": [{"text": "A"}, {"text": "B"}]}}]}
    assert antwort_text(antwort) == "AB"


def test_antwort_ohne_kandidaten_ist_llmfehler():
    with pytest.raises(LLMFehler):
        antwort_text({"candidates": []})
    with pytest.raises(LLMFehler):
        antwort_text({"promptFeedback": {"blockReason": "SAFETY"}})


def test_antwort_ohne_text_ist_llmfehler():
    with pytest.raises(LLMFehler):
        antwort_text({"candidates": [{"content": {"parts": []}}]})
    with pytest.raises(LLMFehler):
        antwort_text({"candidates": [{"finishReason": "SAFETY"}]})


def test_nutzung_ausgabe_ist_gesamt_minus_eingabe():
    assert nutzung_aus_antwort(ANTWORT) == (10, 8)


def test_nutzung_ohne_gesamtzahl_zaehlt_kandidaten():
    antwort = {"usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 5}}
    assert nutzung_aus_antwort(antwort) == (10, 5)


def test_nutzung_fehlende_felder_sind_null():
    assert nutzung_aus_antwort({}) == (0, 0)