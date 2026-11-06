from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.db import check_connection
from app.regeln import ist_gueltige_anmeldung
from app.session_db import anmeldung_setzen, einwilligung_setzen, session_anlegen

app = FastAPI(title="Starboxx Scout")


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