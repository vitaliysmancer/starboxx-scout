import pytest

from app.kosten import budget_aufgebraucht, kosten


def test_kosten_null_tokens():
    assert kosten(0, 0) == 0


def test_kosten_eingabe_und_ausgabe():
    assert kosten(1_000_000, 1_000_000) == pytest.approx(1.75)


def test_kosten_kleine_menge():
    assert kosten(2000, 500) == pytest.approx(0.0005 + 0.00075)


def test_kosten_negative_tokens_sind_fehler():
    with pytest.raises(ValueError):
        kosten(-1, 0)


def test_budget_unter_limit():
    assert budget_aufgebraucht(7.99, 8.0) is False


def test_budget_genau_am_limit():
    assert budget_aufgebraucht(8.0, 8.0) is True


def test_budget_ueber_limit():
    assert budget_aufgebraucht(9.0, 8.0) is True