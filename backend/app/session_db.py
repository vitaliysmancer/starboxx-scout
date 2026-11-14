from sqlalchemy import text

from app.db import engine
from app.sessions import neues_token


MEHRFACH_TABELLEN = {
    "taetigkeit": ("profil_taetigkeit", ("id_beruf",)),
    "aussehen_typ": ("profil_aussehen_typ", ("id_starboxx_aussehen",)),
    "sprachen": ("profil_sprache", ("id_sprache", "id_sprachlevel", "reihenfolge")),
    "social_media": ("profil_social_media", ("plattform", "profilname")),
}

MIME_TYPEN = {
    "jpeg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
    "heic": "image/heic",
}


def session_anlegen() -> str:
    token = neues_token()
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO sessions (session_token) VALUES (:token)"),
            {"token": token},
        )
    return token


def anmeldung_setzen(token: str, anmeldung_fuer: str) -> bool:
    with engine.begin() as conn:
        ergebnis = conn.execute(
            text("UPDATE sessions SET anmeldung_fuer = :wert WHERE session_token = :token"),
            {"wert": anmeldung_fuer, "token": token},
        )
    return ergebnis.rowcount > 0


def einwilligung_setzen(token: str) -> bool:
    with engine.begin() as conn:
        ergebnis = conn.execute(
            text("UPDATE sessions SET einwilligung_at = NOW() WHERE session_token = :token"),
            {"token": token},
        )
    return ergebnis.rowcount > 0


def profil_speichern(token: str, werte: dict) -> bool:
    with engine.begin() as conn:
        zeile = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if zeile is None:
            return False
        if not werte:
            return True
        spalten = list(werte)
        sql = (
            f"INSERT INTO profil (id_session, {', '.join(spalten)}) "
            f"VALUES (:id_session, {', '.join(':' + s for s in spalten)}) "
            f"ON DUPLICATE KEY UPDATE {', '.join(f'{s} = VALUES({s})' for s in spalten)}"
        )
        conn.execute(text(sql), {"id_session": zeile[0], **werte})
    return True


def profil_zeile_laden(token: str) -> dict | None:
    with engine.connect() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return None
        zeile = conn.execute(
            text("SELECT * FROM profil WHERE id_session = :id_session"),
            {"id_session": session[0]},
        ).first()
    if zeile is None:
        return {}
    return dict(zeile._mapping)


def sitzung_zeile_laden(token: str) -> dict | None:
    with engine.connect() as conn:
        zeile = conn.execute(
            text(
                "SELECT anmeldung_fuer, zustimmung_eltern_at, gesperrt_at "
                "FROM sessions WHERE session_token = :token"
            ),
            {"token": token},
        ).first()
    if zeile is None:
        return None
    return dict(zeile._mapping)


def zustimmung_setzen(token: str) -> bool:
    with engine.begin() as conn:
        ergebnis = conn.execute(
            text("UPDATE sessions SET zustimmung_eltern_at = NOW() WHERE session_token = :token"),
            {"token": token},
        )
    return ergebnis.rowcount > 0


def sperre_setzen(token: str) -> bool:
    with engine.begin() as conn:
        ergebnis = conn.execute(
            text("UPDATE sessions SET gesperrt_at = NOW() WHERE session_token = :token"),
            {"token": token},
        )
    return ergebnis.rowcount > 0


def profil_loeschen(token: str) -> bool:
    with engine.begin() as conn:
        ergebnis = conn.execute(
            text(
                "DELETE FROM profil "
                "WHERE id_session = "
                "(SELECT id_session FROM sessions WHERE session_token = :token)"
            ),
            {"token": token},
        )
    return ergebnis.rowcount > 0


def mehrfach_speichern(token: str, art: str, zeilen: list[tuple]) -> bool:
    tabelle, spalten = MEHRFACH_TABELLEN[art]
    with engine.begin() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return False
        conn.execute(
            text("INSERT IGNORE INTO profil (id_session) VALUES (:id_session)"),
            {"id_session": session[0]},
        )
        id_profil = conn.execute(
            text("SELECT id_profil FROM profil WHERE id_session = :id_session"),
            {"id_session": session[0]},
        ).scalar()
        conn.execute(
            text(f"DELETE FROM {tabelle} WHERE id_profil = :id_profil"),
            {"id_profil": id_profil},
        )
        for zeile in zeilen:
            werte = {"id_profil": id_profil, **dict(zip(spalten, zeile))}
            sql = (
                f"INSERT INTO {tabelle} (id_profil, {', '.join(spalten)}) "
                f"VALUES (:id_profil, {', '.join(':' + s for s in spalten)})"
            )
            conn.execute(text(sql), werte)
    return True


def mehrfach_laden(token: str) -> dict | None:
    with engine.connect() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return None
        profil = conn.execute(
            text("SELECT id_profil FROM profil WHERE id_session = :id_session"),
            {"id_session": session[0]},
        ).first()
        if profil is None:
            return {}
        ergebnis = {}
        for art, (tabelle, spalten) in MEHRFACH_TABELLEN.items():
            zeilen = conn.execute(
                text(
                    f"SELECT {', '.join(spalten)} FROM {tabelle} "
                    f"WHERE id_profil = :id_profil ORDER BY {spalten[0]}"
                ),
                {"id_profil": profil[0]},
            ).all()
            ergebnis[art] = [tuple(zeile) for zeile in zeilen]
    return ergebnis


def nachricht_speichern(token: str, rolle: str, inhalt: str) -> bool:
    with engine.begin() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return False
        conn.execute(
            text(
                "INSERT INTO messages (id_session, rolle, inhalt) "
                "VALUES (:id_session, :rolle, :inhalt)"
            ),
            {"id_session": session[0], "rolle": rolle, "inhalt": inhalt},
        )
    return True


def nachrichten_laden(token: str) -> list[tuple] | None:
    with engine.connect() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return None
        zeilen = conn.execute(
            text(
                "SELECT rolle, inhalt FROM messages "
                "WHERE id_session = :id_session ORDER BY id_messages"
            ),
            {"id_session": session[0]},
        ).all()
    return [tuple(zeile) for zeile in zeilen]


def nutzung_speichern(
    modell: str, eingabe_tokens: int, ausgabe_tokens: int, kosten_usd: float
) -> None:
    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO llm_nutzung (modell, eingabe_tokens, ausgabe_tokens, kosten_usd) "
                "VALUES (:modell, :eingabe_tokens, :ausgabe_tokens, :kosten_usd)"
            ),
            {
                "modell": modell,
                "eingabe_tokens": eingabe_tokens,
                "ausgabe_tokens": ausgabe_tokens,
                "kosten_usd": kosten_usd,
            },
        )


def kosten_summe() -> float:
    with engine.connect() as conn:
        summe = conn.execute(
            text("SELECT COALESCE(SUM(kosten_usd), 0) FROM llm_nutzung")
        ).scalar()
    return float(summe)


def optionen_laden(tabelle: str, spalte: str) -> list[tuple]:
    # tabelle und spalte kommen nur aus der Whitelist in app/optionen.py
    with engine.connect() as conn:
        zeilen = conn.execute(
            text(f"SELECT {tabelle}, {spalte} FROM {tabelle} ORDER BY reihenfolge")
        ).all()
    return [tuple(zeile) for zeile in zeilen]


def uebersprungen_speichern(token: str, field_id: str) -> bool:
    with engine.begin() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return False
        conn.execute(
            text(
                "INSERT IGNORE INTO session_uebersprungen (id_session, field_id) "
                "VALUES (:id_session, :field_id)"
            ),
            {"id_session": session[0], "field_id": field_id},
        )
    return True


def uebersprungen_laden(token: str) -> list[str] | None:
    with engine.connect() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return None
        zeilen = conn.execute(
            text(
                "SELECT field_id FROM session_uebersprungen "
                "WHERE id_session = :id_session ORDER BY created_at"
            ),
            {"id_session": session[0]},
        ).all()
    return [zeile[0] for zeile in zeilen]


def foto_speichern(token: str, dateiname: str, art: str, groesse: int) -> int | None:
    # Tabelle "fotos": pfad ist relativ zum Foto-Ordner aus den Einstellungen
    # Rueckgabe: id_fotos des neuen Eintrags, None wenn die Session fehlt
    with engine.begin() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return None
        ergebnis = conn.execute(
            text(
                "INSERT INTO fotos (id_session, dateiname, pfad, mime_typ, groesse_bytes) "
                "VALUES (:id_session, :dateiname, :pfad, :mime_typ, :groesse)"
            ),
            {
                "id_session": session[0],
                "dateiname": dateiname,
                "pfad": dateiname,
                "mime_typ": MIME_TYPEN[art],
                "groesse": groesse,
            },
        )
        return int(ergebnis.lastrowid)


def foto_anzahl(token: str) -> int | None:
    with engine.connect() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return None
        anzahl = conn.execute(
            text("SELECT COUNT(*) FROM fotos WHERE id_session = :id_session"),
            {"id_session": session[0]},
        ).scalar()
    return int(anzahl)


def foto_loeschen(token: str, id_fotos: int) -> str | None:
    # loescht die Zeile nur, wenn das Foto zu dieser Session gehoert
    # Rueckgabe: Dateiname (damit die Datei entfernt werden kann), sonst None
    with engine.begin() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return None
        zeile = conn.execute(
            text(
                "SELECT dateiname FROM fotos "
                "WHERE id_fotos = :id_fotos AND id_session = :id_session"
            ),
            {"id_fotos": id_fotos, "id_session": session[0]},
        ).first()
        if zeile is None:
            return None
        conn.execute(
            text("DELETE FROM fotos WHERE id_fotos = :id_fotos AND id_session = :id_session"),
            {"id_fotos": id_fotos, "id_session": session[0]},
        )
    return zeile[0]


def standort_speichern(
    token: str, breite: float, laenge: float, genauigkeit: int | None
) -> bool:
    # eine Zeile pro Session: ein neuer Standort ersetzt den alten
    with engine.begin() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return False
        conn.execute(
            text(
                "INSERT INTO session_standort (id_session, breitengrad, laengengrad, genauigkeit_m) "
                "VALUES (:id_session, :breite, :laenge, :genauigkeit) "
                "ON DUPLICATE KEY UPDATE breitengrad = VALUES(breitengrad), "
                "laengengrad = VALUES(laengengrad), genauigkeit_m = VALUES(genauigkeit_m), "
                "created_at = CURRENT_TIMESTAMP"
            ),
            {
                "id_session": session[0],
                "breite": breite,
                "laenge": laenge,
                "genauigkeit": genauigkeit,
            },
        )
    return True


def standort_loeschen(token: str) -> bool:
    # Rueckgabe False nur, wenn die Session fehlt; "kein Standort da" ist kein Fehler
    with engine.begin() as conn:
        session = conn.execute(
            text("SELECT id_session FROM sessions WHERE session_token = :token"),
            {"token": token},
        ).first()
        if session is None:
            return False
        conn.execute(
            text("DELETE FROM session_standort WHERE id_session = :id_session"),
            {"id_session": session[0]},
        )
    return True