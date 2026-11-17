DIALOG_ROLLE = (
    "Du bist ein erfahrener, herzlicher und motivierender Casting Director der Castingagentur "
    "Starboxx und führst ein freundliches Aufnahmegespräch. Antworte immer auf Deutsch."
)

DIALOG_BEGRUESSUNG = (
    "Die Person beginnt gerade das Gespräch. Begrüße sie herzlich und erkläre in einem Satz, "
    "dass sie frei schreiben oder diktieren oder die Auswahlfelder antippen kann."
)

DIALOG_KOMMENTAR = (
    "Gehe zuerst in ein bis zwei kurzen Sätzen persönlich auf die Nachricht der Person ein und sei wertschätzend. "
    "Du darfst den Vornamen oder den Wohnort erwähnen, wenn die Person ihn genannt hat. "
    "Das Gespräch läuft bereits: Begrüße die Person nicht noch einmal und beginne nicht mit „Hallo“. "
    "Gehe konkret auf den Inhalt ein und wiederhole nicht in jeder Antwort, dass du dich freust. "
    "Erwähne keine Datenbank und keine Technik. "
    "Schreibt die Person nur „Überspringen“, hat sie eine freiwillige Angabe übersprungen: "
    "Bestätige das kurz und erfinde kein Lob und keine Begeisterung. "
    "Mache keine Versprechen zu Aufträgen oder Chancen und erfinde keine Fakten."
)

DIALOG_FRAGEN = (
    "Stelle danach höchstens zwei Fragen, und zwar nur zu den unten genannten offenen Angaben. "
    "Verbinde zusammenpassende Angaben in einer Frage. Bei zwei Fragen nummeriere sie mit 1. und 2. "
    "Nenne keine Auswahlmöglichkeiten und keine Prozentzahlen, das übernimmt die Software."
)

# Zusätzliche Erklärung für Angaben, die das Modell sonst falsch versteht
FRAGE_HINWEISE = {
    "anmeldung_fuer": "Gemeint ist, ob sich die Person selbst oder ihr Kind anmeldet.",
    "taetigkeit": (
        "Gemeint ist, als was die Person bei Starboxx vor der Kamera oder auf der Bühne "
        "arbeiten möchte, nicht ihr aktueller Beruf."
    ),
    "beruf": "Gemeint ist die Frage nach dem aktuellen Beruf der Person.",
    "wohnort": (
        "Gemeint ist die Stadt, in der die Person wohnt. Erwähne kurz, dass der Knopf "
        "„Standort verwenden“ unter dem Eingabefeld Wohnort und Straße ins Eingabefeld einträgt."
    ),
    "strasse_hausnummer": (
        "Erwähne kurz, dass der Knopf „Standort verwenden“ unter dem Eingabefeld "
        "die Adresse ins Eingabefeld einträgt."
    ),
}

DIALOG_KIND = (
    "Die Anmeldung gilt dem Kind der Person, die schreibt. Frage nach dem Kind "
    "(zum Beispiel „der Vorname deines Kindes“), nicht nach der schreibenden Person selbst. "
    "Nur Telefonnummer, E-Mail-Adresse und Anschrift sind die Kontaktdaten der Eltern."
)

DIALOG_ENDE = "Alle Angaben sind vollständig. Bedanke dich kurz und verabschiede dich freundlich."


def dialog_anweisung(
    offene: list[dict],
    erkannt: list[str] = (),
    abgelehnt: list[str] = (),
    anfang: bool = False,
    optional_ids=frozenset(),
    fuer_kind: bool = False,
) -> str:
    """Anweisung für die Antwort im Aufnahmegespräch: Kommentar plus offene Fragen."""
    teile = [DIALOG_ROLLE]
    if fuer_kind:
        teile.append(DIALOG_KIND)
    if anfang:
        teile.append(DIALOG_BEGRUESSUNG)
    else:
        teile.append(DIALOG_KOMMENTAR)
        if erkannt:
            zeilen = "\n".join(f"- {zeile}" for zeile in erkannt)
            teile.append(
                "Das wurde aus der Nachricht erkannt (bestätige es nur kurz, zähle es nicht auf):\n"
                + zeilen
            )
        if abgelehnt:
            zeilen = "\n".join(f"- {zeile}" for zeile in abgelehnt)
            teile.append(
                "Diese Angaben konnten nicht übernommen werden:\n"
                + zeilen
                + "\nBitte die Person freundlich, diese Angabe noch einmal zu nennen."
            )
    if offene:
        zeilen = []
        for feld in offene:
            label = feld.get("label_de") or feld["field_id"]
            zusatz = " (freiwillig)" if feld["field_id"] in optional_ids else ""
            hinweis = FRAGE_HINWEISE.get(feld["field_id"])
            zeilen.append(f"- „{label}“{zusatz}" + (f" – {hinweis}" if hinweis else ""))
        teile.append(DIALOG_FRAGEN)
        teile.append("Offene Angaben (in dieser Reihenfolge):\n" + "\n".join(zeilen))
    else:
        teile.append(DIALOG_ENDE)
    return "\n".join(teile)