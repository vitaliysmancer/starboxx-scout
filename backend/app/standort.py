import math


def _ist_zahl(wert) -> bool:
    return (
        isinstance(wert, (int, float))
        and not isinstance(wert, bool)
        and math.isfinite(wert)
    )


def standort_fehler(breite, laenge) -> str | None:
    # prueft nur, ob die Koordinaten gueltig sind; gespeichert werden sie nicht
    if not _ist_zahl(breite) or not _ist_zahl(laenge):
        return "Ungueltiger Standort"
    if not -90 <= breite <= 90:
        return "Der Breitengrad muss zwischen -90 und 90 liegen"
    if not -180 <= laenge <= 180:
        return "Der Laengengrad muss zwischen -180 und 180 liegen"
    return None