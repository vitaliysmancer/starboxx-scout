from sqlalchemy import text

from app.db import engine
from app.sessions import neues_token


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
                "SELECT anmeldung_fuer, zustimmung_eltern_at "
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