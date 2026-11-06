from app.regeln import darf_weiter


def test_selbst_ab_18():
    assert darf_weiter("selbst", True, False) is True


def test_selbst_unter_18_mit_zustimmung():
    assert darf_weiter("selbst", False, True) is True


def test_selbst_unter_18_ohne_zustimmung():
    assert darf_weiter("selbst", False, False) is False


def test_kind_unter_18_ohne_zustimmung():
    assert darf_weiter("kind", False, False) is True


def test_kind_ab_18_ohne_zustimmung():
    assert darf_weiter("kind", True, False) is False


def test_andere_ab_18_ohne_zustimmung():
    assert darf_weiter("andere", True, False) is False


def test_andere_unter_18_ohne_zustimmung():
    assert darf_weiter("andere", False, False) is True

def test_unbekannter_wert():
    assert darf_weiter("xyz", False, False) is False
