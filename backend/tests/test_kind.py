from datetime import date

from app.anweisung import dialog_anweisung
from app.dialog_schritt import schritt_ausfuehren
from app.extraktion import extraktion_anweisung
from app.llm import MockLLM

HAARFARBE = {"field_id": "haarfarbe", "label_de": "Haarfarbe"}
VORNAME = {"field_id": "vorname", "label_de": "Vorname", "type": "text", "required": True}
HEUTE = date(2026, 11, 17)


def schritt(antworten):
    llm = MockLLM(["{}", "Antwort"])
    schritt_ausfuehren("Hallo", [VORNAME], antworten, [], HEUTE, llm, lambda feld_id, wert: {"status": "ok"})
    return llm


# ---------- Antwort-Anweisung ----------


def test_bei_anmeldung_fuer_ein_kind_wird_nach_dem_kind_gefragt():
    text = dialog_anweisung([HAARFARBE], fuer_kind=True)
    assert "Kind der Person, die schreibt" in text
    assert "nicht nach der schreibenden Person" in text
    assert "Kontaktdaten der Eltern" in text


def test_ohne_kind_gibt_es_keinen_kind_hinweis():
    assert "Kind der Person" not in dialog_anweisung([HAARFARBE])


# ---------- Lese-Anweisung ----------


def test_lesen_bei_kind_nimmt_nur_angaben_zum_kind():
    text = extraktion_anweisung([VORNAME], fuer_kind=True)
    assert "Kind der schreibenden Person" in text
    assert "keine Angaben über die schreibende Person" in text


def test_lesen_ohne_kind_hat_keinen_kind_hinweis():
    assert "Kind der schreibenden Person" not in extraktion_anweisung([VORNAME])


# ---------- im Gesprächsschritt ----------


def test_bei_kind_kennen_lesen_und_antworten_den_kind_hinweis():
    llm = schritt({"anmeldung_fuer": "kind"})
    assert "Kind der schreibenden Person" in llm.anweisungen[0]
    assert "Kind der Person, die schreibt" in llm.anweisungen[1]


def test_bei_selbst_gibt_es_keinen_kind_hinweis():
    llm = schritt({"anmeldung_fuer": "selbst"})
    assert "Kind der schreibenden Person" not in llm.anweisungen[0]
    assert "Kind der Person, die schreibt" not in llm.anweisungen[1]