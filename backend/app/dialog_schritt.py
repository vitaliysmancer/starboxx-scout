from app.anweisung import dialog_anweisung
from app.dialog import antworten_ergaenzen, darf_uebersprungen, next_field, next_fields
from app.extraktion import (
    ExtraktionsFehler,
    extrahierbare_felder,
    extraktion_anweisung,
    extraktion_parsen,
    extraktion_pruefen,
)
from app.sedcard import fortschritt_prozent, sedcard_bauen

FRAGEN_PRO_SCHRITT = 2


def status_bauen(
    felder: list[dict],
    antworten: dict,
    uebersprungen,
    heute,
    bezeichnungen=None,
    anzahl: int = FRAGEN_PRO_SCHRITT,
) -> dict:
    """Stand des Gesprächs ohne KI: Fortschritt, Sedcard und die nächsten offenen Fragen."""
    ergaenzt = antworten_ergaenzen(antworten, heute)
    offene = next_fields(felder, ergaenzt, uebersprungen, anzahl)
    return {
        "fortschritt": fortschritt_prozent(felder, ergaenzt, uebersprungen),
        "sedcard": sedcard_bauen(felder, ergaenzt, heute, bezeichnungen),
        "offene": offene,
        "fertig": not offene,
        "antworten": ergaenzt,
    }


def schritt_ausfuehren(
    nachricht: str,
    felder: list[dict],
    antworten: dict,
    uebersprungen,
    heute,
    llm,
    speichern,
    bezeichnungen=None,
    anfang: bool = False,
    lesen: bool = True,
    anzahl: int = FRAGEN_PRO_SCHRITT,
) -> dict:
    """Ein Gesprächsschritt: Angaben aus der Nachricht lesen, speichern, nächste Fragen stellen.

    speichern(field_id, wert) liefert {"status": "ok"}, {"gesperrt": True} oder {"fehler": "..."}.
    Beim Anfang und bei einer Auswahl per Schaltfläche (lesen=False) wird nichts gelesen.
    """
    antworten = dict(antworten)
    fuer_kind = antworten.get("anmeldung_fuer") == "kind"
    erkannt = {}
    abgelehnt = {}

    if lesen and not anfang:
        lesbar = extrahierbare_felder(felder, antworten)
        frage = next_field(felder, antworten_ergaenzen(antworten, heute), uebersprungen)
        anweisung = extraktion_anweisung(lesbar, frage, heute, fuer_kind)
        rohtext = llm.antwort_erzeugen([{"role": "user", "content": nachricht}], anweisung, als_json=True)
        try:
            kandidaten = extraktion_parsen(rohtext)
        except ExtraktionsFehler:
            kandidaten = {}
        gueltig, abgelehnt = extraktion_pruefen({f["field_id"]: f for f in lesbar}, kandidaten)
        for feld in lesbar:  # Schema-Reihenfolge
            feld_id = feld["field_id"]
            if feld_id not in gueltig:
                continue
            ergebnis = speichern(feld_id, gueltig[feld_id])
            if ergebnis.get("gesperrt"):
                return {"gesperrt": True}
            if ergebnis.get("fehler"):
                abgelehnt[feld_id] = ergebnis["fehler"]
                continue
            erkannt[feld_id] = gueltig[feld_id]
            antworten[feld_id] = gueltig[feld_id]

    status = status_bauen(felder, antworten, uebersprungen, heute, bezeichnungen, anzahl)
    if abgelehnt:
        # erst die abgelehnten Angaben klären, noch keine neuen Fragen
        status["offene"] = [f for f in felder if f["field_id"] in abgelehnt][:anzahl]
    offene = status["offene"]
    felder_nach_id = {f["field_id"]: f for f in felder}
    neu = sedcard_bauen(felder, erkannt, heute, bezeichnungen)
    erkannt_zeilen = [f"{e['label']}: {', '.join(e['werte'])}" for e in neu]
    abgelehnt_zeilen = [
        f"{felder_nach_id[fid].get('label_de', fid)}: {fehler}" for fid, fehler in abgelehnt.items()
    ]
    optional_ids = {f["field_id"] for f in offene if darf_uebersprungen(f, status["antworten"])}
    anweisung = dialog_anweisung(offene, erkannt_zeilen, abgelehnt_zeilen, anfang, optional_ids, fuer_kind)
    text = llm.antwort_erzeugen([{"role": "user", "content": nachricht}], anweisung)

    return {"antwort": text, "erkannt": erkannt, "abgelehnt": abgelehnt, **status}