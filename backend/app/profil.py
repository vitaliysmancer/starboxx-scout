from datetime import datetime

SPALTEN = {
    "geburtsdatum": "geburtsdatum",
    "strasse_hausnummer": "strasse_hausnummer",
    "telefonnummer": "telefonnummer",
    "email": "email",
    "haarfarbe": "id_haarfarbe",
    "haarlaenge": "id_haarlaenge",
    "augenfarbe": "id_augenfarbe",
    "koerpergroesse": "koerpergroesse",
    "gewicht": "gewicht",
    "beruf": "beruf_freitext",
    "konfektion": "id_konfektion",
    "konfektionsgroesse": "id_konfektionsgroesse",
    "schuhgroesse": "schuhgroesse",
    "brustumfang": "brustumfang",
    "vorname": "vorname",
    "nachname": "nachname",
    "wohnort": "wohnort",
    "faehigkeiten": "faehigkeiten",
    "dialekte": "dialekte",
    "projekt_rubriken": "projekt_rubriken",
    "anrede": "anrede",
    "familienstand": "familienstand",
    "plz": "plz",
    "land": "id_land",
    "nationalitaet": "id_nationalitaet",
    "mobilnummer": "mobilnummer",
    "taille": "taille",
    "huefte": "huefte",
    "kuenstlername": "kuenstlername",
    "schauspielausbildung": "schauspielausbildung",
    "vita": "vita",
    "sportarten": "sportarten",
    "musikalische_faehigkeiten": "musikalische_faehigkeiten",
    "kinderanzahl": "kinderanzahl",
    "zwilling": "zwilling",
    "bemerkungen": "bemerkungen",
}

# Listen stehen mit Komma getrennt in einer Spalte
LISTEN_FELDER = ("dialekte", "projekt_rubriken")
TEXT_FELDER = (
    "vorname",
    "nachname",
    "wohnort",
    "faehigkeiten",
    "plz",
    "kuenstlername",
    "schauspielausbildung",
    "vita",
    "sportarten",
    "musikalische_faehigkeiten",
    "bemerkungen",
)

ID_FELDER = ("haarfarbe", "haarlaenge", "augenfarbe", "konfektion", "konfektionsgroesse", "land", "nationalitaet")

FELDER = {spalte: feld for feld, spalte in SPALTEN.items()}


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
        elif feld == "email":
            wert = wert.strip().lower()
        elif feld in TEXT_FELDER:
            wert = wert.strip()
        elif feld in LISTEN_FELDER:
            wert = ",".join(dict.fromkeys(wert))
        ergebnis[spalte] = wert
    return ergebnis


def antworten_aus_profil(zeile: dict) -> dict:
    ergebnis = {}
    for spalte, wert in zeile.items():
        if spalte not in FELDER:
            continue
        if wert is None:
            continue
        feld = FELDER[spalte]
        if feld in ID_FELDER:
            wert = str(wert)
        elif feld == "geburtsdatum":
            wert = wert.strftime("%d.%m.%Y")
        elif feld == "schuhgroesse":
            wert = float(wert)
        elif feld in LISTEN_FELDER:
            wert = [teil for teil in wert.split(",") if teil]
            if not wert:
                continue
        elif feld in TEXT_FELDER and not wert:
            continue
        ergebnis[feld] = wert
    return ergebnis