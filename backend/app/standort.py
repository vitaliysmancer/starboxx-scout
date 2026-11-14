import math

# 3 Nachkommastellen entsprechen etwa 100 Metern: reicht fuer Stadt und Bezirk,
# eine Hausadresse ist daraus nicht mehr ablesbar
NACHKOMMASTELLEN = 3


def _ist_zahl(wert) -> bool:
    return (
        isinstance(wert, (int, float))
        and not isinstance(wert, bool)
        and math.isfinite(wert)
    )


def standort_fehler(breite, laenge, genauigkeit=None) -> str | None:
    if not _ist_zahl(breite) or not _ist_zahl(laenge):
        return "Ungueltiger Standort"
    if not -90 <= breite <= 90:
        return "Der Breitengrad muss zwischen -90 und 90 liegen"
    if not -180 <= laenge <= 180:
        return "Der Laengengrad muss zwischen -180 und 180 liegen"
    if genauigkeit is not None and (not _ist_zahl(genauigkeit) or genauigkeit < 0):
        return "Ungueltige Genauigkeit"
    return None


def standort_runden(breite: float, laenge: float) -> tuple[float, float]:
    return round(breite, NACHKOMMASTELLEN), round(laenge, NACHKOMMASTELLEN)