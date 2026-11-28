import httpx
import pytest

from app import adresse
from app.adresse import (
    AdressFehler,
    adresse_suchen,
    strasse_hausnummer_aus,
    vorschlag_aus_antwort,
)


class FalscheAntwort:
    def __init__(self, daten):
        self.daten = daten

    def raise_for_status(self):
        pass

    def json(self):
        return self.daten


def test_strasse_und_hausnummer_werden_zusammengesetzt():
    assert strasse_hausnummer_aus({"road": "Rosenweg", "house_number": "12"}) == "Rosenweg 12"


def test_ohne_hausnummer_nur_die_strasse():
    assert strasse_hausnummer_aus({"road": "Rosenweg"}) == "Rosenweg"


def test_fussgaengerstrasse_zaehlt_als_strasse():
    assert strasse_hausnummer_aus({"pedestrian": "Alte Gasse", "house_number": "3"}) == "Alte Gasse 3"


def test_ohne_strasse_kein_vorschlag():
    assert strasse_hausnummer_aus({"postcode": "12619", "city": "Berlin"}) is None


def test_vorschlag_mit_plz_und_ort():
    daten = {
        "address": {
            "road": "Rosenweg",
            "house_number": "12",
            "postcode": "12619",
            "city": "Berlin",
        }
    }
    assert vorschlag_aus_antwort(daten) == {
        "strasse_hausnummer": "Rosenweg 12",
        "plz": "12619",
        "ort": "Berlin",
        "land": None,
    }


def test_ort_kommt_auch_aus_town():
    daten = {"address": {"road": "Dorfstrasse", "town": "Kleinstadt"}}
    vorschlag = vorschlag_aus_antwort(daten)
    assert vorschlag["ort"] == "Kleinstadt"
    assert vorschlag["plz"] is None


def test_antwort_mit_fehler_gibt_none():
    assert vorschlag_aus_antwort({"error": "Unable to geocode"}) is None


def test_antwort_ohne_strasse_gibt_none():
    assert vorschlag_aus_antwort({"address": {"city": "Berlin"}}) is None


def test_unerwartete_form_gibt_none():
    assert vorschlag_aus_antwort(None) is None
    assert vorschlag_aus_antwort(["x"]) is None


def test_adresse_suchen_reicht_die_genauen_koordinaten_weiter():
    gesehen = []

    def abrufen(breite, laenge):
        gesehen.append((breite, laenge))
        return {"address": {"road": "Rosenweg", "house_number": "12"}}

    ergebnis = adresse_suchen(52.52437, 13.41053, abrufen)
    assert gesehen == [(52.52437, 13.41053)]
    assert ergebnis["strasse_hausnummer"] == "Rosenweg 12"


def test_netzwerkfehler_wird_zu_adressfehler():
    def abrufen(breite, laenge):
        raise httpx.ConnectError("keine Verbindung")

    with pytest.raises(AdressFehler):
        adresse_suchen(52.5, 13.4, abrufen)


def test_ungueltige_antwort_wird_zu_adressfehler():
    def abrufen(breite, laenge):
        raise ValueError("kein JSON")

    with pytest.raises(AdressFehler):
        adresse_suchen(52.5, 13.4, abrufen)


def test_anfrage_an_nominatim_hat_user_agent_und_parameter(monkeypatch):
    gesehen = {}

    def falsches_get(url, params=None, headers=None, timeout=None):
        gesehen.update(url=url, params=params, headers=headers, timeout=timeout)
        return FalscheAntwort({"address": {"road": "Rosenweg"}})

    monkeypatch.setattr(adresse.httpx, "get", falsches_get)
    daten = adresse.nominatim_abrufen(52.52437, 13.41053)
    assert daten == {"address": {"road": "Rosenweg"}}
    assert gesehen["params"]["lat"] == 52.52437
    assert gesehen["params"]["lon"] == 13.41053
    assert gesehen["params"]["format"] == "jsonv2"
    assert gesehen["params"]["addressdetails"] == 1
    assert gesehen["params"]["accept-language"] == "de"
    assert "StarboxxScout" in gesehen["headers"]["User-Agent"]
    assert gesehen["timeout"] is not None