import re
from datetime import date, datetime

# Sitzungsfelder gehören nicht auf die Karte der Person
NICHT_ANZEIGEN = frozenset({"anmeldung_fuer", "person_ab_18", "zustimmung_eltern_at"})
EINHEIT = re.compile(r"^(?P<name>.+?) \((?P<einheit>cm|kg)\)$")


def alter_in_jahren(geburtsdatum: date, heute: date) -> int:
    jahre = heute.year - geburtsdatum.year
    if (heute.month, heute.day) < (geburtsdatum.month, geburtsdatum.day):
        jahre -= 1
    return jahre


def _bezeichnung(feld: dict, wert, bezeichnungen: dict) -> str:
    # Auswahlwerte aus dem Schema, sonst aus den Listen der Datenbank
    zuordnung = {o["value"]: o["label_de"] for o in feld.get("options", [])}
    zuordnung.update(bezeichnungen.get(feld["field_id"], {}))
    return zuordnung.get(str(wert), str(wert))


def _anzeige(feld: dict, wert, heute: date, bezeichnungen: dict) -> list[str]:
    feld_id = feld["field_id"]
    if feld_id == "geburtsdatum":
        try:
            datum = datetime.strptime(wert, "%d.%m.%Y").date()
        except (ValueError, TypeError):
            return [str(wert)]
        return [f"{wert} ({alter_in_jahren(datum, heute)} Jahre)"]
    if feld_id == "social_media" and isinstance(wert, list):
        return [f"{k.get('plattform', '')}: {k.get('profilname', '')}" for k in wert if isinstance(k, dict)]
    if isinstance(wert, list):
        return [_bezeichnung(feld, w, bezeichnungen) for w in wert]
    return [_bezeichnung(feld, wert, bezeichnungen)]


def sedcard_bauen(felder: list[dict], antworten: dict, heute: date, bezeichnungen: dict | None = None) -> list[dict]:
    """Die bisherigen Angaben in Schema-Reihenfolge: [{field_id, label, werte}]."""
    bezeichnungen = bezeichnungen or {}
    karte = []
    for feld in felder:
        feld_id = feld["field_id"]
        if feld_id in NICHT_ANZEIGEN or feld_id not in antworten:
            continue
        label = feld.get("label_de", feld_id)
        werte = _anzeige(feld, antworten[feld_id], heute, bezeichnungen)
        treffer = EINHEIT.match(label)
        if treffer:
            label = treffer["name"]
            werte = [f"{w} {treffer['einheit']}" for w in werte]
        karte.append({"field_id": feld_id, "label": label, "werte": werte})
    return karte


def fortschritt_prozent(felder: list[dict], antworten: dict, uebersprungen=()) -> int:
    """Anteil der erledigten Angaben an allen aktuell fälligen Angaben (0 bis 100)."""
    from app.dialog import is_applicable

    gesamt = 0
    erledigt = 0
    for feld in felder:
        if feld.get("type") == "cross_field_rule" or "computed_from" in feld:
            continue
        feld_id = feld["field_id"]
        beantwortet = feld_id in antworten or feld_id in uebersprungen
        if beantwortet:
            gesamt += 1
            erledigt += 1
        elif is_applicable(feld, antworten):
            gesamt += 1
    if gesamt == 0:
        return 0
    return round(100 * erledigt / gesamt)