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
from app.vertiefung import bisherige_angabe, erweiterbare_felder, vertiefung_themen, zusammenfuehren

FRAGEN_PRO_SCHRITT = 2


def status_bauen(
    felder: list[dict],
    antworten: dict,
    uebersprungen,
    heute,
    bezeichnungen=None,
    anzahl: int = FRAGEN_PRO_SCHRITT,
    beendet: bool = False,
) -> dict:
    """Stand des Gesprächs ohne KI: Fortschritt, Sedcard und die nächsten offenen Fragen.

    fertig: alle Fragen beantwortet. vertiefung: fertig, aber das Gespräch läuft weiter,
    bis die Person auf „Beenden“ tippt (beendet).
    """
    ergaenzt = antworten_ergaenzen(antworten, heute)
    offene = next_fields(felder, ergaenzt, uebersprungen, anzahl)
    return {
        "fortschritt": fortschritt_prozent(felder, ergaenzt, uebersprungen),
        "sedcard": sedcard_bauen(felder, ergaenzt, heute, bezeichnungen),
        "offene": offene,
        "fertig": not offene,
        "vertiefung": not offene and not beendet,
        "beendet": beendet,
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
    runde: int = 0,
) -> dict:
    """Ein Gesprächsschritt: Angaben aus der Nachricht lesen, speichern, nächste Fragen stellen.

    speichern(field_id, wert) liefert {"status": "ok"}, {"gesperrt": True} oder {"fehler": "..."}.
    Beim Anfang und bei einer Auswahl per Schaltfläche (lesen=False) wird nichts gelesen.
    In der Vertiefung (alle Fragen beantwortet) werden Texte und Listen ergänzt statt ersetzt.
    """
    antworten = dict(antworten)
    fuer_kind = antworten.get("anmeldung_fuer") == "kind"
    erkannt = {}
    abgelehnt = {}

    in_vertiefung = bool(antworten) and not next_fields(
        felder, antworten_ergaenzen(antworten, heute), uebersprungen, 1
    )

    if lesen and not anfang:
        lesbar = extrahierbare_felder(felder, antworten)
        bisher = {}
        if in_vertiefung:
            nach_id = {f["field_id"]: f for f in lesbar}
            for feld in erweiterbare_felder(felder, antworten):
                if feld["field_id"] in antworten and feld["field_id"] not in nach_id:
                    nach_id[feld["field_id"]] = feld
                    bisher[feld["field_id"]] = bisherige_angabe(feld, antworten[feld["field_id"]])
            lesbar = [f for f in felder if f["field_id"] in nach_id]
        frage = next_field(felder, antworten_ergaenzen(antworten, heute), uebersprungen)
        anweisung = extraktion_anweisung(lesbar, frage, heute, fuer_kind, bisher)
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
            neu = gueltig[feld_id]
            wert = neu
            if feld_id in bisher:
                wert = zusammenfuehren(feld_id, antworten[feld_id], neu)
                if wert == antworten[feld_id]:
                    continue  # steht schon da
            ergebnis = speichern(feld_id, wert)
            if ergebnis.get("gesperrt"):
                return {"gesperrt": True}
            if ergebnis.get("fehler"):
                abgelehnt[feld_id] = ergebnis["fehler"]
                continue
            erkannt[feld_id] = neu
            antworten[feld_id] = wert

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
    themen = []
    if not offene:
        themen = vertiefung_themen(felder, status["antworten"], uebersprungen, runde)
    anweisung = dialog_anweisung(
        offene, erkannt_zeilen, abgelehnt_zeilen, anfang, optional_ids, fuer_kind, themen
    )
    text = llm.antwort_erzeugen([{"role": "user", "content": nachricht}], anweisung)

    return {"antwort": text, "erkannt": erkannt, "abgelehnt": abgelehnt, **status}