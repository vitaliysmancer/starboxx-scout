from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.db import check_connection
from app.dialog import antworten_ergaenzen, dialog_fields, ist_optional, next_field
from app.regeln import bmi_warnung, ist_gesperrt, ist_gueltige_anmeldung
from app.schema import load_schema
from app.session_db import anmeldung_setzen, einwilligung_setzen, session_anlegen

app = FastAPI(title="Starboxx Scout")


class NaechsteFrageEingabe(BaseModel):
    antworten: dict = {}


class AnmeldungEingabe(BaseModel):
    anmeldung_fuer: str


@app.get("/health")
def health():
    check_connection()
    return {"status": "ok"}


@app.post("/sessions")
def sessions_erstellen():
    token = session_anlegen()
    return {"session_token": token}


@app.post("/sessions/{token}/einwilligung")
def einwilligung(token: str):
    if not einwilligung_setzen(token):
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    return {"status": "ok"}


@app.post("/sessions/{token}/anmeldung")
def anmeldung(token: str, eingabe: AnmeldungEingabe):
    if not ist_gueltige_anmeldung(eingabe.anmeldung_fuer):
        raise HTTPException(status_code=400, detail="Ungueltiger Wert")
    if not anmeldung_setzen(token, eingabe.anmeldung_fuer):
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    return {"status": "ok"}


@app.post("/dialog/naechste-frage")
def naechste_frage(eingabe: NaechsteFrageEingabe):
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    antworten = antworten_ergaenzen(eingabe.antworten, heute)
    if ist_gesperrt(antworten):
        return {"fertig": False, "gesperrt": True}
    hinweise = []
    if bmi_warnung(antworten):
        hinweise.append("bmi_pruefen")
    feld = next_field(dialog_fields(load_schema()), antworten)
    if feld is None:
        return {"fertig": True, "hinweise": hinweise}
    return {
        "fertig": False,
        "field_id": feld["field_id"],
        "label": feld.get("label_de"),
        "hinweise": hinweise,
        "optional": ist_optional(feld, antworten),
    }