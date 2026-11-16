from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4
from zoneinfo import ZoneInfo

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError

from app.adresse import AdressFehler, adresse_suchen
from app.anweisung import anweisung_fuer_antworten
from app.config import settings
from app.cors import origins_aus_text
from app.db import check_connection
from app.dialog import darf_uebersprungen, dialog_fields
from app.fotos import MAX_BYTES, bildart_erkennen, dateiendung, foto_fehler
from app.llm import BudgetFehler, LLMFehler, get_llm
from app.mehrfach import (
    antwort_uebernehmen,
    antworten_aus_mehrfach,
    aussehen_keys,
    ist_sprach_platzhalter,
    social_media_fehler,
    social_media_zeilen,
    sprachen_doppelt,
    sprachen_zeilen,
    taetigkeit_ids,
)
from app.nachrichten import nachricht_fehler, verlauf_fuer_modell
from app.optionen import ohne_platzhalter, optionen_formatieren, optionen_quelle
from app.profil import antworten_aus_profil, profil_werte
from app.regeln import ist_gueltige_anmeldung
from app.schema import load_schema
from app.session_db import (
    anmeldung_setzen,
    einwilligung_setzen,
    foto_anzahl,
    foto_loeschen,
    foto_speichern,
    mehrfach_laden,
    mehrfach_speichern,
    nachricht_speichern,
    nachrichten_laden,
    optionen_laden,
    profil_loeschen,
    profil_speichern,
    profil_zeile_laden,
    session_anlegen,
    sitzung_zeile_laden,
    sperre_setzen,
    standort_loeschen,
    standort_speichern,
    uebersprungen_laden,
    uebersprungen_speichern,
    zustimmung_setzen,
)
from app.sitzung import ist_session_gesperrt, ist_verworfen
from app.standort import standort_fehler, standort_runden
from app.validation import validate_value
from app.zustand import antworten_aus_sitzung, frage_zustand

app = FastAPI(title="Starboxx Scout")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins_aus_text(settings.cors_origins),
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)

SPRACH_FELDER = ("sprache_1", "sprachkenntnis_1", "sprache_2", "sprachkenntnis_2")
MODELL_MAX_ZEICHEN = 12000
llm = get_llm(settings.llm_anbieter, settings.gemini_api_key, settings.gemini_model)


class NaechsteFrageEingabe(BaseModel):
    antworten: dict = {}
    uebersprungen: list[str] = []


class AnmeldungEingabe(BaseModel):
    anmeldung_fuer: str


class AntwortEingabe(BaseModel):
    field_id: str
    wert: Any


class NachrichtEingabe(BaseModel):
    inhalt: str


class StandortEingabe(BaseModel):
    breitengrad: float
    laengengrad: float
    genauigkeit_m: float | None = None


class KoordinatenEingabe(BaseModel):
    breitengrad: float
    laengengrad: float


def antworten_sammeln(token: str, sitzung: dict) -> dict | None:
    # alle bisherigen Antworten: Profil + Mehrfachfelder + Sitzungsfelder
    zeile = profil_zeile_laden(token)
    if zeile is None:
        return None
    antworten = antworten_aus_profil(zeile)
    antworten.update(antworten_aus_mehrfach(mehrfach_laden(token)))
    antworten.update(antworten_aus_sitzung(sitzung))
    return antworten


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


@app.post("/sessions/{token}/antworten")
def antwort_annehmen(token: str, eingabe: AntwortEingabe):
    # 0) Gesperrte Sessions nehmen nichts mehr an
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        return {"fertig": False, "gesperrt": True}

    # 1) Sitzungsfelder: liegen in "sessions", nicht in "profil"
    if eingabe.field_id == "anmeldung_fuer":
        if not ist_gueltige_anmeldung(eingabe.wert):
            raise HTTPException(status_code=400, detail="Ungueltiger Wert")
        if not anmeldung_setzen(token, eingabe.wert):
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        return {"status": "ok"}

    if eingabe.field_id == "zustimmung_eltern_at":
        if eingabe.wert is not True:
            raise HTTPException(status_code=400, detail="Zustimmung muss true sein")
        if not zustimmung_setzen(token):
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        return {"status": "ok"}

    # 2) Profilfelder: validieren
    felder = {f["field_id"]: f for f in dialog_fields(load_schema())}
    feld = felder.get(eingabe.field_id)
    if feld is None:
        raise HTTPException(status_code=400, detail="Unbekanntes Feld")

    # 2a) Ueberspringen: wert null heisst "dieses Feld ueberspringen"
    if eingabe.wert is None:
        antworten = antworten_sammeln(token, sitzung)
        if antworten is None:
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        if not darf_uebersprungen(feld, antworten):
            raise HTTPException(status_code=400, detail="Dieses Feld ist Pflicht")
        if not uebersprungen_speichern(token, eingabe.field_id):
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        return {"status": "ok"}

    # Form von Social Media pruefen, bevor irgendetwas darauf zugreift
    if eingabe.field_id == "social_media":
        form_fehler = social_media_fehler(eingabe.wert)
        if form_fehler:
            raise HTTPException(status_code=400, detail=form_fehler)

    fehler = validate_value(feld, eingabe.wert)
    if fehler:
        raise HTTPException(status_code=400, detail=fehler)

    # 2b) Mehrfachfelder: eigene Tabellen, die ganze Liste wird ersetzt
    if eingabe.field_id == "taetigkeit":
        art = "taetigkeit"
        zeilen = [(i,) for i in taetigkeit_ids(eingabe.wert)]
    elif eingabe.field_id == "aussehen_typ":
        art = "aussehen_typ"
        zeilen = [(k,) for k in aussehen_keys(eingabe.wert)]
    elif eingabe.field_id == "social_media":
        art = "social_media"
        zeilen = social_media_zeilen(eingabe.wert)
    elif eingabe.field_id in SPRACH_FELDER:
        # die Platzhalter-Sprache "Bitte waehlen" ist keine Antwort
        if eingabe.field_id in ("sprache_1", "sprache_2") and ist_sprach_platzhalter(eingabe.wert):
            raise HTTPException(status_code=400, detail="Bitte eine Sprache waehlen")
        daten = mehrfach_laden(token)
        if daten is None:
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        # bei Sprachwechsel wird der alte Level dieses Platzes verworfen
        antworten = antwort_uebernehmen(
            antworten_aus_mehrfach(daten), eingabe.field_id, eingabe.wert
        )
        nummer = eingabe.field_id[-1]
        if eingabe.field_id.startswith("sprachkenntnis_") and ("sprache_" + nummer) not in antworten:
            raise HTTPException(status_code=400, detail="Zuerst die Sprache angeben")
        if sprachen_doppelt(antworten):
            raise HTTPException(status_code=400, detail="Zwei Sprachen duerfen nicht gleich sein")
        try:
            zeilen = sprachen_zeilen(antworten)
        except ValueError:
            raise HTTPException(status_code=400, detail="Ungueltiger Wert")
        art = "sprachen"
    else:
        art = None
    if art is not None:
        try:
            gespeichert = mehrfach_speichern(token, art, zeilen)
        except IntegrityError:
            raise HTTPException(status_code=400, detail="Ungueltige Auswahl")
        if not gespeichert:
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        return {"status": "ok"}

    # 2c) Einfache Profilfelder
    werte = profil_werte({eingabe.field_id: eingabe.wert})
    if not werte:
        raise HTTPException(status_code=400, detail="Feld wird noch nicht gespeichert")

    # 3) Regel "verwerfen": vor dem Speichern pruefen (sitzung wurde oben geladen)
    profil = profil_zeile_laden(token)
    if profil is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    if ist_verworfen(profil, sitzung, eingabe.field_id, eingabe.wert, heute):
        profil_loeschen(token)
        sperre_setzen(token)
        return {"fertig": False, "gesperrt": True}

    # 4) Speichern (ungueltige IDs / Fremdschluessel ergeben 400 statt Serverfehler)
    try:
        gespeichert = profil_speichern(token, werte)
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Ungueltige Auswahl")
    if not gespeichert:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    return {"status": "ok"}


@app.get("/sessions/{token}/antworten")
def antworten_lesen(token: str):
    zeile = profil_zeile_laden(token)
    if zeile is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    antworten = antworten_aus_profil(zeile)
    antworten.update(antworten_aus_mehrfach(mehrfach_laden(token)))
    return {"antworten": antworten}


@app.get("/sessions/{token}/fortsetzen")
def fortsetzen(token: str):
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        return {"antworten": {}, "fertig": False, "gesperrt": True}
    antworten = antworten_sammeln(token, sitzung)
    if antworten is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    uebersprungen = uebersprungen_laden(token) or []
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    zustand = frage_zustand(dialog_fields(load_schema()), dict(antworten), heute, uebersprungen)
    return {"antworten": antworten, **zustand}


@app.get("/optionen/{name}")
def optionen_lesen(name: str):
    quelle = optionen_quelle(name)
    if quelle is None:
        raise HTTPException(status_code=404, detail="Unbekannte Optionsliste")
    tabelle, spalte = quelle
    return {"optionen": ohne_platzhalter(optionen_formatieren(optionen_laden(tabelle, spalte)))}


@app.post("/sessions/{token}/messages")
def nachricht_annehmen(token: str, eingabe: NachrichtEingabe):
    fehler = nachricht_fehler("user", eingabe.inhalt)
    if fehler:
        raise HTTPException(status_code=400, detail=fehler)
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        raise HTTPException(status_code=403, detail="Session gesperrt")
    if not nachricht_speichern(token, "user", eingabe.inhalt):
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    zeilen = nachrichten_laden(token)
    verlauf = verlauf_fuer_modell(zeilen, MODELL_MAX_ZEICHEN)

    # Systemanweisung: der Code bestimmt die nächste Frage, die KI formuliert sie nur
    zeile = profil_zeile_laden(token)
    antworten = antworten_aus_profil(zeile) if zeile is not None else {}
    antworten.update(antworten_aus_mehrfach(mehrfach_laden(token)))
    antworten.update(antworten_aus_sitzung(sitzung))
    uebersprungen = uebersprungen_laden(token) or []
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    anweisung = anweisung_fuer_antworten(
        dialog_fields(load_schema()), antworten, heute, uebersprungen
    )

    try:
        antwort = llm.antwort_erzeugen(verlauf, anweisung)
    except BudgetFehler:
        raise HTTPException(status_code=503, detail="Budget aufgebraucht")
    except LLMFehler:
        raise HTTPException(status_code=502, detail="KI nicht erreichbar")
    nachricht_speichern(token, "assistant", antwort)
    return {"antwort": antwort}


@app.get("/sessions/{token}/messages")
def nachrichten_lesen(token: str):
    zeilen = nachrichten_laden(token)
    if zeilen is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    return {"nachrichten": [{"rolle": rolle, "inhalt": inhalt} for rolle, inhalt in zeilen]}


@app.post("/sessions/{token}/fotos")
def foto_annehmen(token: str, datei: UploadFile = File(...)):
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        raise HTTPException(status_code=403, detail="Session gesperrt")
    anzahl = foto_anzahl(token)
    if anzahl is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")

    # hoechstens MAX_BYTES + 1 lesen: reicht, um "zu gross" zu erkennen
    daten = datei.file.read(MAX_BYTES + 1)
    fehler = foto_fehler(daten, anzahl)
    if fehler:
        raise HTTPException(status_code=400, detail=fehler)

    # Original unveraendert speichern (EXIF bleibt erhalten), Name erzeugt der Server
    art = bildart_erkennen(daten)
    dateiname = f"{uuid4().hex}.{dateiendung(art)}"
    ordner = Path(settings.foto_ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    pfad = ordner / dateiname
    pfad.write_bytes(daten)
    foto_id = foto_speichern(token, dateiname, art, len(daten))
    if foto_id is None:
        pfad.unlink(missing_ok=True)
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    return {"status": "ok", "anzahl": anzahl + 1, "id": foto_id}


@app.delete("/sessions/{token}/fotos/{id_fotos}")
def foto_entfernen(token: str, id_fotos: int):
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        raise HTTPException(status_code=403, detail="Session gesperrt")
    dateiname = foto_loeschen(token, id_fotos)
    if dateiname is None:
        raise HTTPException(status_code=404, detail="Foto nicht gefunden")
    # nur der Dateiname zaehlt: die Datei kann den Foto-Ordner nie verlassen
    (Path(settings.foto_ordner) / Path(dateiname).name).unlink(missing_ok=True)
    return {"status": "ok"}


@app.post("/sessions/{token}/standort")
def standort_annehmen(token: str, eingabe: StandortEingabe):
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        raise HTTPException(status_code=403, detail="Session gesperrt")
    fehler = standort_fehler(eingabe.breitengrad, eingabe.laengengrad, eingabe.genauigkeit_m)
    if fehler:
        raise HTTPException(status_code=400, detail=fehler)
    # gespeichert wird nur der gerundete Standort (etwa 100 m genau)
    breite, laenge = standort_runden(eingabe.breitengrad, eingabe.laengengrad)
    genauigkeit = None if eingabe.genauigkeit_m is None else round(eingabe.genauigkeit_m)
    if not standort_speichern(token, breite, laenge, genauigkeit):
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    return {"status": "ok"}


@app.delete("/sessions/{token}/standort")
def standort_entfernen(token: str):
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        raise HTTPException(status_code=403, detail="Session gesperrt")
    if not standort_loeschen(token):
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    return {"status": "ok"}


@app.post("/sessions/{token}/adresse-vorschlag")
def adresse_vorschlagen(token: str, eingabe: KoordinatenEingabe):
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        raise HTTPException(status_code=403, detail="Session gesperrt")
    fehler = standort_fehler(eingabe.breitengrad, eingabe.laengengrad)
    if fehler:
        raise HTTPException(status_code=400, detail=fehler)
    # die Koordinaten gehen nur an den Adressdienst und werden nicht gespeichert
    try:
        vorschlag = adresse_suchen(eingabe.breitengrad, eingabe.laengengrad)
    except AdressFehler:
        raise HTTPException(status_code=502, detail="Adressdienst nicht erreichbar")
    return {"vorschlag": vorschlag}


@app.post("/dialog/naechste-frage")
def naechste_frage(eingabe: NaechsteFrageEingabe):
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    return frage_zustand(
        dialog_fields(load_schema()), eingabe.antworten, heute, eingabe.uebersprungen
    )