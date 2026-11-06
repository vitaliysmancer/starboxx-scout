import secrets


def neues_token() -> str:
    return secrets.token_urlsafe(32)