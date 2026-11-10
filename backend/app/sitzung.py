def antworten_aus_sitzung(zeile: dict) -> dict:
    ergebnis = {}
    if zeile.get("anmeldung_fuer") is not None:
        ergebnis["anmeldung_fuer"] = zeile["anmeldung_fuer"]
    if zeile.get("zustimmung_eltern_at") is not None:
        ergebnis["zustimmung_eltern_at"] = True
    return ergebnis