from app.dialog import is_applicable

# Höchstens so viele Nachrichten der Person pro Sitzung (schützt vor unbegrenzten KI-Kosten)
NACHRICHTEN_MAX = 100

# Themen, die Scout pro Runde der KI zur Auswahl gibt
THEMEN_PRO_RUNDE = 4

# Angaben, die in der Vertiefung ergänzt werden dürfen: Texte werden angehängt, Listen erweitert
ERWEITERBAR = (
    "faehigkeiten",
    "sportarten",
    "musikalische_faehigkeiten",
    "schauspielausbildung",
    "vita",
    "bemerkungen",
    "dialekte",
    "projekt_rubriken",
)

# Freie Texte werden mit Leerzeichen angehängt, kurze Aufzählungen mit Komma
FREITEXT = ("vita", "bemerkungen")


def zusammenfuehren(feld_id: str, alt, neu):
    """Verbindet die bisherige Angabe mit der neuen, ohne etwas doppelt zu speichern."""
    if isinstance(alt, list):
        return list(alt) + [wert for wert in neu if wert not in alt]
    neu = neu.strip()
    if feld_id in FREITEXT:
        schon_da = neu.lower() in alt.lower()
        trenner = " "
    else:
        schon_da = neu.lower() in [teil.strip().lower() for teil in alt.split(",")]
        trenner = ", "
    if not neu or schon_da:
        return alt
    return alt + trenner + neu


def erweiterbare_felder(felder: list[dict], antworten: dict) -> list[dict]:
    """Felder, die zur Tätigkeit passen und ergänzt werden dürfen (Schema-Reihenfolge)."""
    return [f for f in felder if f["field_id"] in ERWEITERBAR and is_applicable(f, antworten)]


def bisherige_angabe(feld: dict, wert) -> str:
    """Die gespeicherte Angabe als Text, zum Beispiel für die Anweisung an die KI."""
    if isinstance(wert, list):
        namen = {o["value"]: o["label_de"] for o in feld.get("options", [])}
        return ", ".join(namen.get(w, str(w)) for w in wert)
    return str(wert)


def vertiefung_themen(felder, antworten, uebersprungen, runde, anzahl=THEMEN_PRO_RUNDE):
    """Themen für die nächste Frage als Liste von (Feld, bisherige Angabe).

    Zuerst kommen Angaben, die noch fehlen (übersprungene zuerst), danach schon
    beantwortete zum Ergänzen. Mit jeder Runde rücken die Themen weiter.
    """
    kandidaten = erweiterbare_felder(felder, antworten)
    offen = [f for f in kandidaten if f["field_id"] not in antworten]
    offen.sort(key=lambda f: f["field_id"] not in uebersprungen)
    beantwortet = [f for f in kandidaten if f["field_id"] in antworten]
    reihe = offen + beantwortet
    if not reihe:
        return []
    start = (runde * 2) % len(reihe)
    reihe = reihe[start:] + reihe[:start]
    return [
        (f, bisherige_angabe(f, antworten[f["field_id"]]) if f["field_id"] in antworten else "")
        for f in reihe[:anzahl]
    ]