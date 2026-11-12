# Name für die API -> (Tabelle = Id-Spalte, Textspalte)
OPTIONEN = {
    "sprachen": ("id_sprache", "sprache_de"),
    "sprachlevel": ("id_sprachlevel", "sprachlevel_de"),
    "konfektionsgroessen": ("id_konfektionsgroesse", "konfektionsgroesse"),
    "konfektion": ("id_konfektion", "konfektion_de"),
}


def optionen_quelle(name: str):
    """Gibt (Tabelle, Spalte) zurück oder None, wenn der Name unbekannt ist."""
    return OPTIONEN.get(name)


def optionen_formatieren(zeilen):
    """Macht aus DB-Zeilen (id, text) eine Liste für die API.

    Die id ist Text, weil die Validierung Auswahlwerte als Text erwartet:
    Was die API ausgibt, kann der Client unverändert zurückschicken.
    """
    return [{"id": str(id_), "label": str(text).strip()} for id_, text in zeilen]


def ist_platzhalter(label: str) -> bool:
    """True für Einträge wie "-" oder "Bitte wählen", die keine echte Auswahl sind."""
    text = label.strip().lower()
    return text == "" or text == "-" or text.startswith("bitte")


def ohne_platzhalter(optionen):
    return [o for o in optionen if not ist_platzhalter(o["label"])]