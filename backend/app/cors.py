def origins_aus_text(text: str) -> list[str]:
    """Macht aus "http://a.de, http://b.de/" eine Liste ohne Leerzeichen und ohne End-Schrägstrich."""
    origins = []
    for teil in text.split(","):
        adresse = teil.strip().rstrip("/")
        if adresse:
            origins.append(adresse)
    return origins