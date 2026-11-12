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
    """Macht aus DB-Zeilen (id, text) eine Liste für die API."""
    return [{"id": id_, "label": str(text)} for id_, text in zeilen]