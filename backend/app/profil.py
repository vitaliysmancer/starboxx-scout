from datetime import datetime

SPALTEN = {
    "geburtsdatum": "geburtsdatum",
    "strasse_hausnummer": "strasse_hausnummer",
    "telefonnummer": "telefonnummer",
    "haarfarbe": "id_haarfarbe",
    "haarlaenge": "id_haarlaenge",
    "augenfarbe": "id_augenfarbe",
    "koerpergroesse": "koerpergroesse",
    "gewicht": "gewicht",
    "beruf": "beruf_freitext",
}

ID_FELDER = ("haarfarbe", "haarlaenge", "augenfarbe")


def profil_werte(antworten: dict) -> dict:
    ergebnis = {}
    for feld, spalte in SPALTEN.items():
        if feld not in antworten:
            continue
        wert = antworten[feld]
        if feld in ID_FELDER:
            wert = int(wert)
        elif feld == "geburtsdatum":
            wert = datetime.strptime(wert, "%d.%m.%Y").date()
        ergebnis[spalte] = wert
    return ergebnis