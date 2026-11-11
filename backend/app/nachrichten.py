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


def verlauf_fuer_modell(zeilen: list[tuple[str, str]], max_zeichen: int) -> list[dict]:
    ergebnis = []
    summe = 0
    for rolle, inhalt in reversed(zeilen):
        if ergebnis and summe + len(inhalt) > max_zeichen:
            break
        ergebnis.append({"role": rolle, "content": inhalt})
        summe += len(inhalt)
    ergebnis.reverse()
    return ergebnis