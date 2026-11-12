import pytest

from app.llm import LLMFehler, MockLLM, get_llm

VERLAUF = [{"role": "user", "content": "Hallo"}]


def test_mock_gibt_antworten_der_reihe_nach():
    llm = MockLLM(["A", "B"])
    assert llm.antwort_erzeugen(VERLAUF) == "A"
    assert llm.antwort_erzeugen(VERLAUF) == "B"


def test_mock_wiederholt_letzte_antwort():
    llm = MockLLM(["A"])
    llm.antwort_erzeugen(VERLAUF)
    assert llm.antwort_erzeugen(VERLAUF) == "A"


def test_mock_hat_standardantwort():
    antwort = MockLLM().antwort_erzeugen(VERLAUF)
    assert isinstance(antwort, str) and antwort.strip()


def test_mock_merkt_sich_den_verlauf():
    llm = MockLLM(["A"])
    llm.antwort_erzeugen(VERLAUF)
    assert llm.aufrufe == [VERLAUF]


def test_mock_leerer_verlauf_ist_fehler():
    with pytest.raises(ValueError):
        MockLLM().antwort_erzeugen([])


def test_get_llm_mock():
    assert isinstance(get_llm("mock"), MockLLM)


def test_get_llm_unbekannter_anbieter():
    with pytest.raises(ValueError):
        get_llm("gibt-es-nicht")


def test_get_llm_ignoriert_gross_und_leerzeichen():
    assert isinstance(get_llm("  Mock "), MockLLM)


def test_get_llm_leer_ist_mock():
    assert isinstance(get_llm(""), MockLLM)


def test_mock_ausfall_wirft_llmfehler():
    llm = MockLLM(ausfall=True)
    with pytest.raises(LLMFehler):
        llm.antwort_erzeugen(VERLAUF)


def test_llmfehler_ist_eine_exception():
    assert issubclass(LLMFehler, Exception)


def test_get_llm_gemini_ohne_schluessel_ist_fehler():
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        get_llm(" Gemini ")


def test_mock_merkt_sich_die_systemanweisung():
    llm = MockLLM(["A"])
    llm.antwort_erzeugen(VERLAUF, "Sei freundlich.")
    assert llm.anweisungen == ["Sei freundlich."]


def test_mock_ohne_systemanweisung_speichert_none():
    llm = MockLLM(["A"])
    llm.antwort_erzeugen(VERLAUF)
    assert llm.anweisungen == [None]