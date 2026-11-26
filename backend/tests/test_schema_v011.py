import pytest

from app.dialog import dialog_fields, next_fields
from app.schema import load_schema
from app.validation import validate_value

FELDER = dialog_fields(load_schema())
NACH_ID = {f["field_id"]: f for f in FELDER}

DIALEKTE = [
    "berlinerisch", "bayrisch", "norddeutsch", "kölsch", "hessisch",
    "fränkisch", "sächsisch", "schwäbisch", "platt", "keine",
]
RUBRIKEN = [
    "spielfilme", "kampagnen-werbung", "shows", "automobiles",
    "fashion", "events", "entertainment", "musik",
]


def ids(felder):
    return [f["field_id"] for f in felder]


@pytest.mark.parametrize(
    "feld_id, typ, pflicht",
    [
        ("vorname", "text", True),
        ("nachname", "text", True),
        ("wohnort", "text", True),
        ("dialekte", "multi_choice", False),
        ("faehigkeiten", "text", False),
        ("projekt_rubriken", "multi_choice", False),
    ],
)
def test_neue_felder_sind_im_schema(feld_id, typ, pflicht):
    assert NACH_ID[feld_id]["type"] == typ
    assert NACH_ID[feld_id]["required"] is pflicht


def test_dialekte_und_rubriken_haben_die_vorgegebenen_werte():
    assert [o["value"] for o in NACH_ID["dialekte"]["options"]] == DIALEKTE
    assert [o["value"] for o in NACH_ID["projekt_rubriken"]["options"]] == RUBRIKEN


def test_die_bezeichnungen_stehen_im_schema():
    labels = {o["value"]: o["label_de"] for o in NACH_ID["projekt_rubriken"]["options"]}
    assert labels["kampagnen-werbung"] == "Kampagnen / Werbung"


# ---------- Reihenfolge des Gesprächs ----------


def test_gespraech_beginnt_mit_anmeldung_und_bereichen():
    assert ids(next_fields(FELDER, {})) == ["anmeldung_fuer", "taetigkeit"]


def test_danach_kommen_geburtsdatum_und_bereiche():
    assert ids(next_fields(FELDER, {"anmeldung_fuer": "selbst"})) == ["geburtsdatum", "taetigkeit"]


def test_danach_kommen_anrede_und_vorname():
    antworten = {"anmeldung_fuer": "selbst", "geburtsdatum": "15.05.1990", "taetigkeit": ["5"]}
    assert ids(next_fields(FELDER, antworten)) == ["anrede", "vorname"]


def test_dann_kommen_nachname_und_familienstand():
    antworten = {
        "anmeldung_fuer": "selbst", "geburtsdatum": "15.05.1990",
        "taetigkeit": ["5"], "anrede": "frau", "vorname": "Sarah",
    }
    assert ids(next_fields(FELDER, antworten)) == ["nachname", "familienstand"]


def test_dann_kommt_der_wohnort():
    antworten = {
        "anmeldung_fuer": "selbst", "geburtsdatum": "15.05.1990",
        "taetigkeit": ["5"], "anrede": "frau", "vorname": "Sarah",
        "nachname": "Meier", "familienstand": "ledig",
    }
    assert ids(next_fields(FELDER, antworten))[0] == "wohnort"


def test_kontakt_kommt_zuletzt():
    # Telefon und E-Mail sind die letzten Pflichtfelder, danach nur noch die freiwillige Mobilnummer
    assert ids(FELDER)[-3:] == ["telefonnummer", "email", "mobilnummer"]


# ---------- Prüfung ----------


@pytest.mark.parametrize("feld_id", ["vorname", "nachname", "wohnort"])
def test_namen_und_ort_pruefen_die_laenge(feld_id):
    assert validate_value(NACH_ID[feld_id], "Sarah") is None
    assert validate_value(NACH_ID[feld_id], "x" * 101) is not None
    assert validate_value(NACH_ID[feld_id], 5) is not None


def test_faehigkeiten_sind_freitext_mit_grenze():
    assert validate_value(NACH_ID["faehigkeiten"], "Reiten, Klavier, Führerschein B") is None
    assert validate_value(NACH_ID["faehigkeiten"], "x" * 501) is not None


@pytest.mark.parametrize("feld_id, werte", [("dialekte", DIALEKTE), ("projekt_rubriken", RUBRIKEN)])
def test_listen_nehmen_nur_bekannte_werte(feld_id, werte):
    assert validate_value(NACH_ID[feld_id], werte[:2]) is None
    assert validate_value(NACH_ID[feld_id], ["gibt_es_nicht"]) is not None
    assert validate_value(NACH_ID[feld_id], "bayrisch") is not None