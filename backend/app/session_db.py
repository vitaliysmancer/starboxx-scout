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