MAX_BYTES = 15 * 1024 * 1024
MAX_ANZAHL = 5

ENDUNGEN = {"jpeg": "jpg", "png": "png", "webp": "webp", "heic": "heic"}
HEIC_MARKEN = {b"heic", b"heix", b"heim", b"heis", b"hevc", b"hevx", b"mif1", b"msf1"}


def bildart_erkennen(daten: bytes) -> str | None:
    # Die Art wird an den ersten Bytes erkannt, nicht am Dateinamen
    if daten.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if daten.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if daten[:4] == b"RIFF" and daten[8:12] == b"WEBP":
        return "webp"
    if daten[4:8] == b"ftyp" and daten[8:12] in HEIC_MARKEN:
        return "heic"
    return None


def dateiendung(art: str) -> str:
    return ENDUNGEN[art]


def foto_fehler(daten: bytes, anzahl: int) -> str | None:
    if not daten:
        return "Die Datei ist leer"
    if anzahl >= MAX_ANZAHL:
        return f"Maximal {MAX_ANZAHL} Fotos"
    if bildart_erkennen(daten) is None:
        return "Nur Bilder (JPEG, PNG, WebP, HEIC) sind erlaubt"
    if len(daten) > MAX_BYTES:
        return "Die Datei ist zu gross (maximal 15 MB)"
    return None