from app.dialog import dialog_fields, next_fields
from app.schema import load_schema

SCHEMA = load_schema()
FELDER = dialog_fields(SCHEMA)
IDS = [f["field_id"] for f in FELDER]


def test_schema_hat_die_version_0_15():
    assert SCHEMA["_version"] == "0.15"


def test_e_mail_und_telefon_stehen_direkt_nach_dem_namen():
    assert IDS.index("nachname") + 1 == IDS.index("email")
    assert IDS.index("email") + 1 == IDS.index("telefonnummer")


def test_kontakt_kommt_vor_der_anschrift():
    assert IDS.index("telefonnummer") < IDS.index("familienstand") < IDS.index("wohnort")


def test_mobilnummer_bleibt_am_ende_nach_der_telefonnummer():
    assert IDS[-1] == "mobilnummer"


def test_geburtsdatum_und_taetigkeit_kommen_weiter_zuerst():
    assert IDS.index("geburtsdatum") < IDS.index("taetigkeit") < IDS.index("vorname")


def test_dialog_fragt_nach_dem_namen_zuerst_die_e_mail_und_das_telefon():
    antworten = {
        "anmeldung_fuer": "selbst",
        "geburtsdatum": "01.01.1990",
        "taetigkeit": ["5"],
        "anrede": "frau",
        "vorname": "Anna",
        "nachname": "Muster",
    }
    naechste = [f["field_id"] for f in next_fields(FELDER, antworten, anzahl=2)]
    assert naechste == ["email", "telefonnummer"]