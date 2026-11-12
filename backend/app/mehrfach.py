SPRACH_PLATZHALTER_ID = 1
SOCIAL_MEDIA_MAX_LAENGE = 255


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


def sprachen_zeilen(antworten: dict) -> list[tuple[int, int | None, int]]:
    ergebnis = []
    for nummer in ("1", "2"):
        sprache = antworten.get("sprache_" + nummer)
        if sprache is None:
            continue
        level = antworten.get("sprachkenntnis_" + nummer)
        if level is not None:
            level = int(level)
        ergebnis.append((int(sprache), level, int(nummer)))
    return ergebnis


def sprachen_doppelt(antworten: dict) -> bool:
    erste = antworten.get("sprache_1")
    zweite = antworten.get("sprache_2")
    return erste is not None and erste == zweite


def ist_sprach_platzhalter(wert) -> bool:
    try:
        return int(wert) == SPRACH_PLATZHALTER_ID
    except (TypeError, ValueError):
        return False


def social_media_fehler(wert) -> str | None:
    if not isinstance(wert, list):
        return "Social Media muss eine Liste sein"
    for eintrag in wert:
        if not isinstance(eintrag, dict):
            return "Ungueltiger Eintrag"
        for schluessel in ("plattform", "profilname"):
            text = eintrag.get(schluessel)
            if not isinstance(text, str) or not text.strip():
                return "Plattform und Profilname muessen Text sein"
            if len(text) > SOCIAL_MEDIA_MAX_LAENGE:
                return "Text ist zu lang"
    return None


def social_media_zeilen(wert: list) -> list[tuple[str, str]]:
    return [(eintrag["plattform"], eintrag["profilname"]) for eintrag in wert]


def taetigkeit_antwort(ids: list[int]) -> list[str]:
    return [str(i) for i in ids]


def sprachen_antworten(zeilen: list[tuple[int, int | None, int]]) -> dict:
    ergebnis = {}
    for sprache, level, nummer in zeilen:
        ergebnis["sprache_" + str(nummer)] = str(sprache)
        if level is not None:
            ergebnis["sprachkenntnis_" + str(nummer)] = str(level)
    return ergebnis


def social_media_antwort(zeilen: list[tuple[str, str]]) -> list[dict]:
    return [{"plattform": plattform, "profilname": profilname} for plattform, profilname in zeilen]


def antworten_aus_mehrfach(daten: dict) -> dict:
    ergebnis = {}
    if daten.get("taetigkeit"):
        ergebnis["taetigkeit"] = taetigkeit_antwort([zeile[0] for zeile in daten["taetigkeit"]])
    if daten.get("aussehen_typ"):
        ergebnis["aussehen_typ"] = [zeile[0] for zeile in daten["aussehen_typ"]]
    if daten.get("sprachen"):
        ergebnis.update(sprachen_antworten(daten["sprachen"]))
    if daten.get("social_media"):
        ergebnis["social_media"] = social_media_antwort(daten["social_media"])
    return ergebnis


def antwort_uebernehmen(antworten: dict, field_id: str, wert) -> dict:
    neu = dict(antworten)
    alt = neu.get(field_id)
    if field_id.startswith("sprache_") and alt is not None and alt != str(wert):
        nummer = field_id[-1]
        neu.pop("sprachkenntnis_" + nummer, None)
    neu[field_id] = str(wert)
    return neu