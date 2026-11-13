from app.config import settings
from app.dialog import antworten_ergaenzen, ist_optional, next_field
from app.regeln import bmi_warnung, ist_gesperrt


def antworten_aus_sitzung(sitzung: dict) -> dict:
    """Macht aus der sessions-Zeile Antworten im Format des Dialogs."""
    antworten = {}
    if sitzung.get("anmeldung_fuer"):
        antworten["anmeldung_fuer"] = sitzung["anmeldung_fuer"]
    if sitzung.get("zustimmung_eltern_at") is not None:
        antworten["zustimmung_eltern_at"] = True
    return antworten


def optionen_aus_feld(feld: dict):
    """Varianten aus dem Schema als [{"id", "label"}] oder None, wenn es keine gibt."""
    optionen = feld.get("options")
    if not optionen:
        return None
    return [{"id": str(o["value"]), "label": o["label_de"]} for o in optionen]


def frage_zustand(felder: list[dict], antworten: dict, heute) -> dict:
    antworten = antworten_ergaenzen(antworten, heute)
    if ist_gesperrt(antworten):
        return {"fertig": False, "gesperrt": True}
    hinweise = []
    if bmi_warnung(antworten, limit=settings.bmi_limit):
        hinweise.append("bmi_pruefen")
    feld = next_field(felder, antworten)
    if feld is None:
        return {"fertig": True, "hinweise": hinweise}
    return {
        "fertig": False,
        "field_id": feld["field_id"],
        "label": feld.get("label_de"),
        "typ": feld["type"],
        "optionen": optionen_aus_feld(feld),
        "hinweise": hinweise,
        "optional": ist_optional(feld, antworten),
    }