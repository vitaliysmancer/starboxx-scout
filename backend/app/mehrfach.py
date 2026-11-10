def taetigkeit_ids(wert: list) -> list[int]:
    ergebnis = []
    for eintrag in wert:
        zahl = int(eintrag)
        if zahl not in ergebnis:
            ergebnis.append(zahl)
    return ergebnis


def aussehen_keys(wert: list) -> list[str]:
    ergebnis = []
    for eintrag in wert:
        if eintrag not in ergebnis:
            ergebnis.append(eintrag)
    return ergebnis


def sprachen_zeilen(antworten: dict) -> list[tuple[int, int | None]]:
    ergebnis = []
    for nummer in ("1", "2"):
        sprache = antworten.get("sprache_" + nummer)
        if sprache is None:
            continue
        level = antworten.get("sprachkenntnis_" + nummer)
        if level is not None:
            level = int(level)
        ergebnis.append((int(sprache), level))
    return ergebnis


def sprachen_doppelt(antworten: dict) -> bool:
    erste = antworten.get("sprache_1")
    zweite = antworten.get("sprache_2")
    return erste is not None and erste == zweite


def social_media_zeilen(wert: list) -> list[tuple[str, str]]:
    return [(eintrag["plattform"], eintrag["profilname"]) for eintrag in wert]