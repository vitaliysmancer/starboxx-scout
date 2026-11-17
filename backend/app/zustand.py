from app.config import settings
from app.dialog import antworten_ergaenzen, darf_uebersprungen, ist_optional, next_field
from app.optionen import liste_fuer_quelle
from app.regeln import bmi_warnung, ist_gesperrt


def antworten_aus_sitzung(sitzung: dict) -> dict:
    antworten = {}
    if sitzung.get("anmeldung_fuer") is not None:
        antworten["anmeldung_fuer"] = sitzung["anmeldung_fuer"]
    if sitzung.get("zustimmung_eltern_at") is not None:
        antworten["zustimmung_eltern_at"] = True
    return antworten


def optionen_aus_feld(feld: dict):
    optionen = feld.get("options")
    if not optionen:
        return None
    return [{"id": str(o["value"]), "label": o["label_de"]} for o in optionen]


def optionen_quelle_aus_feld(feld: dict):
    if feld.get("options"):
        return None
    return liste_fuer_quelle(feld.get("options_source"))


def frage_beschreibung(feld: dict, antworten: dict) -> dict:
    return {
        "field_id": feld["field_id"],
        "label": feld.get("label_de"),
        "typ": feld["type"],
        "optionen": optionen_aus_feld(feld),
        "optionen_quelle": optionen_quelle_aus_feld(feld),
        "optional": ist_optional(feld, antworten),
        "ueberspringbar": darf_uebersprungen(feld, antworten),
    }


def frage_zustand(felder, antworten, heute, uebersprungen=()) -> dict:
    antworten = antworten_ergaenzen(antworten, heute)
    if ist_gesperrt(antworten):
        return {"fertig": False, "gesperrt": True}
    hinweise = []
    if bmi_warnung(antworten, limit=settings.bmi_limit):
        hinweise.append("bmi_pruefen")
    feld = next_field(felder, antworten, uebersprungen)
    if feld is None:
        return {"fertig": True, "hinweise": hinweise}
    return {"fertig": False, **frage_beschreibung(feld, antworten), "hinweise": hinweise}