GUELTIGE_ANMELDUNGEN = ("selbst", "kind", "andere")


def ist_gueltige_anmeldung(wert: str) -> bool:
    return wert in GUELTIGE_ANMELDUNGEN


def darf_weiter(anmeldung_fuer: str, ab_18: bool, zustimmung_eltern: bool) -> bool:
    if anmeldung_fuer == "selbst":
        if ab_18:
            return True
        return zustimmung_eltern  # unter 18: nur mit Zustimmung der Eltern

    if anmeldung_fuer in ("kind", "andere"):
        return not ab_18  # nur wenn die Person unter 18 ist
        # TODO: bei "andere" noch Erziehungsberechtigte klären (offen)

    return False  # unbekannter Wert