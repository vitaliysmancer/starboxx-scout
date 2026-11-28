from datetime import datetime
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4
from zoneinfo import ZoneInfo

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError

from app.adresse import AdressFehler, adresse_suchen, land_id_finden
from app.config import settings
from app.cors import origins_aus_text
from app.db import check_connection
from app.dialog import darf_uebersprungen, dialog_fields
from app.dialog_schritt import schritt_ausfuehren, status_bauen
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
from app.nachrichten import nachricht_fehler
from app.optionen import liste_fuer_quelle, ohne_platzhalter, optionen_formatieren, optionen_quelle
from app.profil import antworten_aus_profil, profil_werte
from app.regeln import bmi_warnung, ist_gueltige_anmeldung
from app.schema import load_schema
from app.session_db import (
    anmeldung_setzen,
    beenden_setzen,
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
    uebersprungen_laden,
    uebersprungen_speichern,
    zustimmung_setzen,
)
from app.sitzung import ist_session_gesperrt, ist_verworfen
from app.standort import standort_fehler
from app.validation import validate_value
from app.vertiefung import NACHRICHTEN_MAX
from app.zustand import antworten_aus_sitzung, frage_beschreibung, frage_zustand

app = FastAPI(title="Starboxx Scout")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins_aus_text(settings.cors_origins),
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)

SPRACH_FELDER = ("sprache_1", "sprachkenntnis_1", "sprache_2", "sprachkenntnis_2")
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
    # text: Angaben aus dem Text lesen; auswahl: Schaltfläche, nichts lesen; anfang: Begrüßung
    modus: Literal["text", "auswahl", "anfang"] = "text"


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


def antwort_speichern(token: str, sitzung: dict, field_id: str, wert: Any) -> dict:
    # prüft und speichert genau eine Antwort; Fehler als HTTPException
    # 1) Sitzungsfelder: liegen in "sessions", nicht in "profil"
    if field_id == "anmeldung_fuer":
        if not ist_gueltige_anmeldung(wert):
            raise HTTPException(status_code=400, detail="Ungueltiger Wert")
        if not anmeldung_setzen(token, wert):
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        return {"status": "ok"}

    if field_id == "zustimmung_eltern_at":
        if wert is not True:
            raise HTTPException(status_code=400, detail="Zustimmung muss true sein")
        if not zustimmung_setzen(token):
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        return {"status": "ok"}

    # 2) Profilfelder: validieren
    felder = {f["field_id"]: f for f in dialog_fields(load_schema())}
    feld = felder.get(field_id)
    if feld is None:
        raise HTTPException(status_code=400, detail="Unbekanntes Feld")

    # 2a) Ueberspringen: wert null heisst "dieses Feld ueberspringen"
    if wert is None:
        antworten = antworten_sammeln(token, sitzung)
        if antworten is None:
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        if not darf_uebersprungen(feld, antworten):
            raise HTTPException(status_code=400, detail="Dieses Feld ist Pflicht")
        if not uebersprungen_speichern(token, field_id):
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        return {"status": "ok"}

    # Form von Social Media pruefen, bevor irgendetwas darauf zugreift
    if field_id == "social_media":
        form_fehler = social_media_fehler(wert)
        if form_fehler:
            raise HTTPException(status_code=400, detail=form_fehler)

    fehler = validate_value(feld, wert)
    if fehler:
        raise HTTPException(status_code=400, detail=fehler)

    # 2b) Mehrfachfelder: eigene Tabellen, die ganze Liste wird ersetzt
    if field_id == "taetigkeit":
        art = "taetigkeit"
        zeilen = [(i,) for i in taetigkeit_ids(wert)]
    elif field_id == "aussehen_typ":
        art = "aussehen_typ"
        zeilen = [(k,) for k in aussehen_keys(wert)]
    elif field_id == "social_media":
        art = "social_media"
        zeilen = social_media_zeilen(wert)
    elif field_id in SPRACH_FELDER:
        # die Platzhalter-Sprache "Bitte waehlen" ist keine Antwort
        if field_id in ("sprache_1", "sprache_2") and ist_sprach_platzhalter(wert):
            raise HTTPException(status_code=400, detail="Bitte eine Sprache waehlen")
        daten = mehrfach_laden(token)
        if daten is None:
            raise HTTPException(status_code=404, detail="Session nicht gefunden")
        # bei Sprachwechsel wird der alte Level dieses Platzes verworfen
        antworten = antwort_uebernehmen(
            antworten_aus_mehrfach(daten), field_id, wert
        )
        nummer = field_id[-1]
        if field_id.startswith("sprachkenntnis_") and ("sprache_" + nummer) not in antworten:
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
    werte = profil_werte({field_id: wert})
    if not werte:
        raise HTTPException(status_code=400, detail="Feld wird noch nicht gespeichert")

    # 3) Regel "verwerfen": vor dem Speichern pruefen (sitzung wurde oben geladen)
    profil = profil_zeile_laden(token)
    if profil is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    if ist_verworfen(profil, sitzung, field_id, wert, heute):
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


@app.post("/sessions/{token}/antworten")
def antwort_annehmen(token: str, eingabe: AntwortEingabe):
    # Gesperrte Sessions nehmen nichts mehr an
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        return {"fertig": False, "gesperrt": True}
    return antwort_speichern(token, sitzung, eingabe.field_id, eingabe.wert)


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
    beendet = bool(sitzung.get("completed_at"))
    zustand["beendet"] = beendet
    zustand["vertiefung"] = bool(zustand.get("fertig")) and not beendet
    return {"antworten": antworten, **zustand}


@app.get("/optionen/{name}")
def optionen_lesen(name: str):
    quelle = optionen_quelle(name)
    if quelle is None:
        raise HTTPException(status_code=404, detail="Unbekannte Optionsliste")
    tabelle, spalte = quelle
    return {"optionen": ohne_platzhalter(optionen_formatieren(optionen_laden(tabelle, spalte)))}


def bezeichnungen_laden(felder: list[dict]) -> dict:
    """Namen der Listenwerte aus der Datenbank (zum Beispiel Sprachen) für die Sedcard."""
    pro_quelle = {}
    ergebnis = {}
    for feld in felder:
        name = feld.get("options_source")
        if not name or feld.get("options"):
            continue  # Werte mit Namen im Schema brauchen keine Abfrage
        if name not in pro_quelle:
            liste_name = liste_fuer_quelle(name)
            quelle = optionen_quelle(liste_name) if liste_name else None
            if quelle is None:
                pro_quelle[name] = None
            else:
                liste = ohne_platzhalter(optionen_formatieren(optionen_laden(*quelle)))
                pro_quelle[name] = {str(o["id"]): o["label"] for o in liste}
        if pro_quelle[name] is not None:
            ergebnis[feld["field_id"]] = pro_quelle[name]
    return ergebnis


def chat_speicherer(token: str, sitzung: dict):
    # Verbindung zwischen Gesprächsschritt und der bestehenden Speicherlogik
    def speichern(field_id: str, wert: Any) -> dict:
        try:
            return antwort_speichern(token, sitzung, field_id, wert)
        except HTTPException as fehler:
            if fehler.status_code == 404:
                raise
            return {"fehler": str(fehler.detail)}

    return speichern


def fragen_aus_status(status: dict) -> list[dict]:
    return [frage_beschreibung(feld, status["antworten"]) for feld in status["offene"]]


def chat_antwort(ergebnis: dict) -> dict:
    ergebnis = dict(ergebnis)
    ergebnis["fragen"] = fragen_aus_status(ergebnis)
    ergebnis["hinweise"] = ["bmi_pruefen"] if bmi_warnung(ergebnis["antworten"], limit=settings.bmi_limit) else []
    del ergebnis["offene"], ergebnis["antworten"]
    return ergebnis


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
    if sitzung.get("completed_at"):
        raise HTTPException(status_code=409, detail="Gespräch beendet")
    verlauf = nachrichten_laden(token) or []
    gesendet = sum(1 for rolle, _ in verlauf if rolle == "user")
    if gesendet >= NACHRICHTEN_MAX:
        raise HTTPException(
            status_code=429,
            detail=f"Nachrichtenlimit erreicht ({NACHRICHTEN_MAX}). Tippe auf „Beenden“.",
        )
    antworten = antworten_sammeln(token, sitzung)
    if antworten is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    uebersprungen = uebersprungen_laden(token) or []
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()

    # Der Code liest, prüft und speichert die Angaben und bestimmt die nächsten Fragen;
    # die KI liest nur Text und formuliert Kommentar und Fragen.
    felder = dialog_fields(load_schema())
    try:
        ergebnis = schritt_ausfuehren(
            eingabe.inhalt,
            felder,
            antworten,
            uebersprungen,
            heute,
            llm,
            chat_speicherer(token, sitzung),
            bezeichnungen=bezeichnungen_laden(felder),
            anfang=eingabe.modus == "anfang",
            lesen=eingabe.modus == "text",
            runde=gesendet,
        )
    except BudgetFehler:
        raise HTTPException(status_code=503, detail="Budget aufgebraucht")
    except LLMFehler:
        raise HTTPException(status_code=502, detail="KI nicht erreichbar")
    if ergebnis.get("gesperrt"):
        return {"fertig": False, "gesperrt": True}
    if eingabe.modus != "anfang":
        nachricht_speichern(token, "user", eingabe.inhalt)
    nachricht_speichern(token, "assistant", ergebnis["antwort"])
    return chat_antwort(ergebnis)


@app.get("/sessions/{token}/status")
def status_lesen(token: str):
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        return {"fertig": False, "gesperrt": True}
    antworten = antworten_sammeln(token, sitzung)
    if antworten is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    uebersprungen = uebersprungen_laden(token) or []
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    felder = dialog_fields(load_schema())
    status = status_bauen(
        felder,
        antworten,
        uebersprungen,
        heute,
        bezeichnungen_laden(felder),
        beendet=bool(sitzung.get("completed_at")),
    )
    antwort = chat_antwort(status)
    # nach dem Neuladen der Seite weiß die App so, ob die Einwilligung schon vorliegt
    antwort["einwilligung"] = bool(sitzung.get("einwilligung_at"))
    return antwort


@app.post("/sessions/{token}/beenden")
def beenden(token: str):
    sitzung = sitzung_zeile_laden(token)
    if sitzung is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    if ist_session_gesperrt(sitzung):
        raise HTTPException(status_code=403, detail="Session gesperrt")
    if sitzung.get("completed_at"):
        return {"beendet": True}
    antworten = antworten_sammeln(token, sitzung)
    if antworten is None:
        raise HTTPException(status_code=404, detail="Session nicht gefunden")
    uebersprungen = uebersprungen_laden(token) or []
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    felder = dialog_fields(load_schema())
    if not status_bauen(felder, antworten, uebersprungen, heute, None, 1)["fertig"]:
        raise HTTPException(status_code=400, detail="Es fehlen noch Pflichtangaben")
    beenden_setzen(token)
    return {"beendet": True}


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
    if vorschlag:
        # das Land wird in der Länderliste gesucht, damit die Auswahl vorbelegt werden kann
        laender = optionen_laden("id_land", "land_de") if vorschlag.get("land") else []
        vorschlag["land_id"] = land_id_finden(vorschlag.get("land"), laender)
    return {"vorschlag": vorschlag}


@app.post("/dialog/naechste-frage")
def naechste_frage(eingabe: NaechsteFrageEingabe):
    heute = datetime.now(ZoneInfo("Europe/Berlin")).date()
    return frage_zustand(
        dialog_fields(load_schema()), eingabe.antworten, heute, eingabe.uebersprungen
    )