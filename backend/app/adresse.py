import httpx

from app.config import settings

# Schluessel, unter denen Nominatim die Strasse und den Ort liefert
STRASSEN_SCHLUESSEL = ("road", "pedestrian", "footway")
ORTS_SCHLUESSEL = ("city", "town", "village")


class AdressFehler(Exception):
    pass


def _erster_wert(adresse: dict, schluessel: tuple) -> str | None:
    for name in schluessel:
        if adresse.get(name):
            return adresse[name]
    return None


def strasse_hausnummer_aus(adresse: dict) -> str | None:
    strasse = _erster_wert(adresse, STRASSEN_SCHLUESSEL)
    if strasse is None:
        return None
    nummer = adresse.get("house_number")
    return f"{strasse} {nummer}" if nummer else strasse


def vorschlag_aus_antwort(daten) -> dict | None:
    adresse = daten.get("address") if isinstance(daten, dict) else None
    if not isinstance(adresse, dict):
        return None
    strasse = strasse_hausnummer_aus(adresse)
    if strasse is None:
        return None
    return {
        "strasse_hausnummer": strasse,
        "plz": adresse.get("postcode"),
        "ort": _erster_wert(adresse, ORTS_SCHLUESSEL),
    }


def nominatim_abrufen(breite: float, laenge: float) -> dict:
    # Nutzungsregeln des oeffentlichen Dienstes: eigener User-Agent, hoechstens 1 Anfrage pro Sekunde
    antwort = httpx.get(
        settings.nominatim_url,
        params={
            "format": "jsonv2",
            "lat": breite,
            "lon": laenge,
            "addressdetails": 1,
            "zoom": 18,
            "accept-language": "de",
        },
        headers={"User-Agent": settings.nominatim_user_agent},
        timeout=5.0,
    )
    antwort.raise_for_status()
    return antwort.json()


def adresse_suchen(breite: float, laenge: float, abrufen=nominatim_abrufen) -> dict | None:
    try:
        daten = abrufen(breite, laenge)
    except (httpx.HTTPError, ValueError) as fehler:
        raise AdressFehler("Adressdienst nicht erreichbar") from fehler
    return vorschlag_aus_antwort(daten)