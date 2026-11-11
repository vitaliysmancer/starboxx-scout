import pytest

from app.llm import MockLLM, get_llm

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