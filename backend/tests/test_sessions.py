from app.sessions import neues_token


def test_token_ist_text():
    token = neues_token()
    assert isinstance(token, str)


def test_token_laenge():
    token = neues_token()
    assert len(token) <= 50


def test_token_ist_einmalig():
    token1 = neues_token()
    token2 = neues_token()
    assert token1 != token2


def test_token_ist_url_sicher():
    token = neues_token()
    for zeichen in [" ", "/", "+", "="]:
        assert zeichen not in token