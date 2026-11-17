from datetime import date, datetime

from app.alter import ist_ab_18


def _passt(wert, erwartet) -> bool:
    if isinstance(erwartet, list):
        return wert in erwartet
    return wert == erwartet


def _bedingung_erfuellt(bedingung: dict, antworten: dict) -> bool:
    if "field" in bedingung:
        antwort = antworten.get(bedingung["field"], [])
        return any(wert in antwort for wert in bedingung["contains_any"])
    return all(_passt(antworten.get(feld), erwartet) for feld, erwartet in bedingung.items())


def dialog_fields(schema: dict) -> list:
    return schema["sitzung"]["fields"] + schema["fields"]


def is_applicable(feld: dict, antworten: dict) -> bool:
    if feld.get("type") == "cross_field_rule" or "computed_from" in feld:
        return False

    abhaengig = feld.get("depends_on")
    if abhaengig and abhaengig not in antworten:
        return False

    danach = feld.get("ask_after")
    if danach and danach not in antworten:
        return False

    pflicht = feld.get("ask_if")
    angebot = feld.get("offer_if")
    if pflicht or angebot:
        if pflicht and _bedingung_erfuellt(pflicht, antworten):
            return True
        if angebot and _bedingung_erfuellt(angebot, antworten):
            return True
        return False
    return True


def ist_optional(feld: dict, antworten: dict) -> bool:
    pflicht = feld.get("ask_if")
    if pflicht and _bedingung_erfuellt(pflicht, antworten):
        return False
    angebot = feld.get("offer_if")
    if angebot:
        return _bedingung_erfuellt(angebot, antworten)
    return False


def darf_uebersprungen(feld: dict, antworten: dict) -> bool:
    pflicht = feld.get("ask_if")
    if pflicht and _bedingung_erfuellt(pflicht, antworten):
        return False
    angebot = feld.get("offer_if")
    if angebot and _bedingung_erfuellt(angebot, antworten):
        return True
    return not feld.get("required", True)


def next_field(felder: list, antworten: dict, uebersprungen=()):
    for feld in felder:
        if feld["field_id"] in antworten or feld["field_id"] in uebersprungen:
            continue
        if is_applicable(feld, antworten):
            return feld
    return None


def next_fields(felder: list, antworten: dict, uebersprungen=(), anzahl: int = 2) -> list:
    """Die nächsten offenen Felder in Schema-Reihenfolge (höchstens `anzahl`)."""
    ergebnis = []
    for feld in felder:
        if len(ergebnis) >= anzahl:
            break
        if feld["field_id"] in antworten or feld["field_id"] in uebersprungen:
            continue
        if is_applicable(feld, antworten):
            ergebnis.append(feld)
    return ergebnis


def antworten_ergaenzen(antworten: dict, heute: date) -> dict:
    ergebnis = dict(antworten)
    text = antworten.get("geburtsdatum")
    if text:
        try:
            datum = datetime.strptime(text, "%d.%m.%Y").date()
        except ValueError:
            return ergebnis
        ergebnis["person_ab_18"] = ist_ab_18(datum, heute)
    return ergebnis