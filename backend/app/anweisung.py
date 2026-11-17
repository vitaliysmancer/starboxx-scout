from app.dialog import antworten_ergaenzen, darf_uebersprungen, next_field

ROLLE = (
    "Du bist der freundliche Anmelde-Assistent der Castingagentur Starboxx. "
    "Du hilfst Menschen, sich für die Kartei anzumelden. "
    "Antworte immer auf Deutsch, in höchstens zwei kurzen Sätzen."
)

REGELN = (
    "Regeln: Stelle immer nur eine Frage auf einmal. "
    "Gib keine Ratschläge und keine allgemeinen Erklärungen zum Casting. "
    "Frage nur nach der unten genannten Angabe und nach nichts anderem."
)

SIGNALE = (
    "Die Nutzernachrichten „Hallo“ und „Weiter“ sind nur Signale: "
    "„Hallo“ bedeutet Gesprächsbeginn, „Weiter“ bedeutet, dass die nächste Frage "
    "gestellt werden soll. Es sind keine Antworten."
)


def systemanweisung_bauen(feld: dict | None, optional: bool = False) -> str:
    if feld is None:
        ende = "Alle Fragen sind beantwortet. Bedanke dich kurz und verabschiede dich freundlich."
        return f"{ROLLE}\n{REGELN}\n{SIGNALE}\n{ende}"
    frage = feld.get("label_de") or feld["field_id"]
    aufgabe = (
        f"Aktuelle Angabe, nach der du fragst: „{frage}“. "
        "Frage ausschließlich danach und erwähne keine andere Angabe, "
        "auch nicht, wenn die vorherige Frage ein anderes Thema hatte."
    )
    if optional:
        aufgabe += " Diese Angabe ist freiwillig; die Person darf sie überspringen."
    else:
        aufgabe += " Diese Angabe ist ein Pflichtfeld."
    return f"{ROLLE}\n{REGELN}\n{SIGNALE}\n{aufgabe}"


def anweisung_fuer_antworten(felder: list[dict], antworten: dict, heute, uebersprungen=()) -> str:
    antworten = antworten_ergaenzen(antworten, heute)
    feld = next_field(felder, antworten, uebersprungen)
    optional = darf_uebersprungen(feld, antworten) if feld is not None else False
    return systemanweisung_bauen(feld, optional)