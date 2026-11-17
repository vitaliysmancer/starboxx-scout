ERLAUBTE_ROLLEN = ("user", "assistant")
NACHRICHT_MAX_LAENGE = 4000


def nachricht_fehler(rolle, inhalt) -> str | None:
    if rolle not in ERLAUBTE_ROLLEN:
        return "Unbekannte Rolle"
    if not isinstance(inhalt, str) or not inhalt.strip():
        return "Nachricht darf nicht leer sein"
    if len(inhalt) > NACHRICHT_MAX_LAENGE:
        return "Nachricht ist zu lang"
    return None