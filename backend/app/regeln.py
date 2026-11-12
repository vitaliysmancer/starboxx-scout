GUELTIGE_ANMELDUNGEN = ("selbst", "kind", "andere")
BMI_LIMIT = 50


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


def ist_gesperrt(antworten: dict) -> bool:
    anmeldung = antworten.get("anmeldung_fuer")
    ab_18 = antworten.get("person_ab_18")
    if anmeldung is None or ab_18 is None:
        return False
    if anmeldung == "selbst" and not ab_18 and "zustimmung_eltern_at" not in antworten:
        return False
    zustimmung = antworten.get("zustimmung_eltern_at", False)
    return not darf_weiter(anmeldung, ab_18, zustimmung)


def berechne_bmi(groesse_cm: int, gewicht_kg: int) -> float:
    meter = groesse_cm / 100
    return gewicht_kg / meter ** 2


def bmi_warnung(antworten: dict, limit: float = BMI_LIMIT) -> bool:
    groesse = antworten.get("koerpergroesse")
    gewicht = antworten.get("gewicht")
    if groesse is None or gewicht is None:
        return False
    return berechne_bmi(groesse, gewicht) >= limit