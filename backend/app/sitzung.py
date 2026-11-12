from datetime import date

from app.dialog import antworten_ergaenzen
from app.profil import antworten_aus_profil
from app.regeln import ist_gesperrt


def antworten_aus_sitzung(zeile: dict) -> dict:
    ergebnis = {}
    if zeile.get("anmeldung_fuer") is not None:
        ergebnis["anmeldung_fuer"] = zeile["anmeldung_fuer"]
    if zeile.get("zustimmung_eltern_at") is not None:
        ergebnis["zustimmung_eltern_at"] = True
    return ergebnis


def ist_verworfen(profil_zeile: dict, sitzung_zeile: dict, field_id: str, wert, heute: date) -> bool:
    antworten = {}
    antworten.update(antworten_aus_profil(profil_zeile))
    antworten.update(antworten_aus_sitzung(sitzung_zeile))
    antworten[field_id] = wert
    antworten = antworten_ergaenzen(antworten, heute)
    return ist_gesperrt(antworten)


def ist_session_gesperrt(sitzung: dict | None) -> bool:
    """True, wenn die Sitzung schon als gesperrt markiert wurde."""
    if sitzung is None:
        return False
    return sitzung.get("gesperrt_at") is not None