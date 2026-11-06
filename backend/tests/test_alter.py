from datetime import date

from app.alter import alter_in_jahren, ist_ab_18


def test_genau_18_heute():
    geburtsdatum = date(2008, 11, 6)
    heute = date(2026, 11, 6)
    assert ist_ab_18(geburtsdatum, heute) is True
    assert alter_in_jahren(geburtsdatum, heute) == 18


def test_einen_tag_vor_18():
    geburtsdatum = date(2008, 11, 7)
    heute = date(2026, 11, 6)
    assert ist_ab_18(geburtsdatum, heute) is False
    assert alter_in_jahren(geburtsdatum, heute) == 17


def test_einen_tag_nach_18():
    geburtsdatum = date(2008, 11, 5)
    heute = date(2026, 11, 6)
    assert ist_ab_18(geburtsdatum, heute) is True
    assert alter_in_jahren(geburtsdatum, heute) == 18


def test_erwachsener_40():
    geburtsdatum = date(1986, 3, 15)
    heute = date(2026, 11, 6)
    assert ist_ab_18(geburtsdatum, heute) is True
    assert alter_in_jahren(geburtsdatum, heute) == 40


def test_kind_10():
    geburtsdatum = date(2016, 5, 20)
    heute = date(2026, 11, 6)
    assert ist_ab_18(geburtsdatum, heute) is False
    assert alter_in_jahren(geburtsdatum, heute) == 10


# Konvention für den 29. Februar: «Wer am 29.02. geboren ist, gilt in Jahren ohne 29.02. erst ab dem 01.03. als ein Jahr älter.»
def test_schalttag_28_februar():
    geburtsdatum = date(2008, 2, 29)
    heute = date(2026, 2, 28)
    assert ist_ab_18(geburtsdatum, heute) is False


def test_schalttag_1_maerz():
    geburtsdatum = date(2008, 2, 29)
    heute = date(2026, 3, 1)
    assert ist_ab_18(geburtsdatum, heute) is True