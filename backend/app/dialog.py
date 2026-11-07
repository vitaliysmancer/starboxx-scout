from datetime import date, datetime

from app.alter import ist_ab_18


def _bedingung_erfuellt(bedingung: dict, antworten: dict) -> bool:
    if "field" in bedingung:
        antwort = antworten.get(bedingung["field"], [])
        return any(wert in antwort for wert in bedingung["contains_any"])
    return all(antworten.get(feld) == erwartet for feld, erwartet in bedingung.items())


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

    bedingung = feld.get("ask_if")
    if bedingung:
        return _bedingung_erfuellt(bedingung, antworten)
    return True


def next_field(felder: list, antworten: dict):
    for feld in felder:
        if feld["field_id"] in antworten:
            continue
        if is_applicable(feld, antworten):
            return feld
    return None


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