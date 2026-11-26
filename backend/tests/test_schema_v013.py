import pytest

from app.dialog import dialog_fields
from app.extraktion import NICHT_EXTRAHIERBAR
from app.optionen import OPTIONEN, QUELLE_ZU_LISTE
from app.profil import antworten_aus_profil, profil_werte
from app.schema import load_schema
from app.validation import validate_value

SCHEMA = load_schema()
FELDER = dialog_fields(SCHEMA)
NACH_ID = {f["field_id"]: f for f in FELDER}
IDS = [f["field_id"] for f in FELDER]


def werte(feld):
    return [o["value"] for o in NACH_ID[feld]["options"]]


def test_schema_hat_die_version_0_13():
    assert SCHEMA["_version"] == "0.13"


@pytest.mark.parametrize(
    "feld_id, typ, pflicht",
    [
        ("anrede", "single_choice", True),
        ("familienstand", "single_choice", True),
        ("plz", "text", True),
        ("land", "single_choice", True),
        ("nationalitaet", "single_choice", True),
        ("mobilnummer", "phone", False),
    ],
)
def test_neue_felder_sind_im_schema(feld_id, typ, pflicht):
    assert NACH_ID[feld_id]["type"] == typ
    assert NACH_ID[feld_id]["required"] is pflicht


def test_im_portal_pflichtige_felder_sind_auch_hier_pflicht():
    # Portal: Straße/Nr. und „Einsatz als“ tragen ein Sternchen
    assert NACH_ID["strasse_hausnummer"]["required"] is True
    assert NACH_ID["taetigkeit"]["required"] is True


def test_anrede_hat_drei_werte():
    assert werte("anrede") == ["frau", "herr", "divers"]
    labels = [o["label_de"] for o in NACH_ID["anrede"]["options"]]
    assert labels == ["Frau", "Herr", "Divers"]


def test_familienstand_hat_fuenf_werte():
    assert werte("familienstand") == ["ledig", "verheiratet", "geschieden", "verwitwet", "partnerschaft"]
    labels = {o["value"]: o["label_de"] for o in NACH_ID["familienstand"]["options"]}
    assert labels["partnerschaft"] == "in Partnerschaft"


@pytest.mark.parametrize("feld_id", ["land", "nationalitaet"])
def test_land_und_nationalitaet_nutzen_die_laenderliste(feld_id):
    feld = NACH_ID[feld_id]
    assert feld["options_source"] == "id_land"
    assert "options" not in feld
    assert feld_id in NICHT_EXTRAHIERBAR


def test_laenderliste_ist_angebunden():
    assert OPTIONEN["laender"] == ("id_land", "land_de")
    assert QUELLE_ZU_LISTE["id_land"] == "laender"


# ---------- Reihenfolge ----------


def test_anrede_steht_vor_dem_vornamen():
    assert IDS.index("anrede") < IDS.index("vorname")


def test_familienstand_kommt_nach_dem_nachnamen():
    assert IDS.index("nachname") < IDS.index("familienstand") < IDS.index("wohnort")


def test_anschrift_folgt_dem_wohnort_der_reihe_nach():
    kette = ["wohnort", "plz", "land", "nationalitaet", "aussehen_typ"]
    positionen = [IDS.index(f) for f in kette]
    assert positionen == sorted(positionen)


def test_mobilnummer_kommt_nach_der_telefonnummer():
    assert IDS.index("telefonnummer") < IDS.index("mobilnummer")


def test_kontakt_kommt_nach_allen_anderen_pflichtfeldern():
    pflicht = [f["field_id"] for f in FELDER if f.get("required") is True]
    assert pflicht[-2:] == ["telefonnummer", "email"]


# ---------- Prüfung ----------


@pytest.mark.parametrize("plz", ["12627", "8001", "SW1A 1AA", "1010", "75-001"])
def test_gueltige_postleitzahlen(plz):
    assert validate_value(NACH_ID["plz"], plz) is None


@pytest.mark.parametrize("plz", ["", "12", "ab", "12345678901", "12#45", "   "])
def test_ungueltige_postleitzahlen(plz):
    assert validate_value(NACH_ID["plz"], plz) == "Bitte eine gültige Postleitzahl angeben."


@pytest.mark.parametrize("nummer", ["0170 1234567", "+49 170 1234567"])
def test_gueltige_mobilnummer(nummer):
    assert validate_value(NACH_ID["mobilnummer"], nummer) is None


@pytest.mark.parametrize("nummer", ["0170 ABCDEFG", "123456", "0170"])
def test_ungueltige_mobilnummer(nummer):
    assert validate_value(NACH_ID["mobilnummer"], nummer) == "Bitte eine gültige Telefonnummer angeben."


# ---------- Speicherung ----------


def test_neue_felder_werden_in_die_profilspalten_geschrieben():
    ergebnis = profil_werte(
        {
            "anrede": "frau",
            "familienstand": "ledig",
            "plz": " 12627 ",
            "land": "56",
            "nationalitaet": "56",
            "mobilnummer": "0170 1234567",
        }
    )
    assert ergebnis == {
        "anrede": "frau",
        "familienstand": "ledig",
        "plz": "12627",
        "id_land": 56,
        "id_nationalitaet": 56,
        "mobilnummer": "0170 1234567",
    }


def test_neue_felder_werden_beim_lesen_wieder_zu_antworten():
    zeile = {
        "anrede": "herr",
        "familienstand": "verheiratet",
        "plz": "10115",
        "id_land": 56,
        "id_nationalitaet": 100,
        "mobilnummer": "0171 7654321",
    }
    assert antworten_aus_profil(zeile) == {
        "anrede": "herr",
        "familienstand": "verheiratet",
        "plz": "10115",
        "land": "56",
        "nationalitaet": "100",
        "mobilnummer": "0171 7654321",
    }