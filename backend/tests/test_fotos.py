from app.fotos import MAX_ANZAHL, MAX_BYTES, bildart_erkennen, dateiendung, foto_fehler

JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 20
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 20
WEBP = b"RIFF" + b"\x00\x00\x00\x00" + b"WEBP" + b"\x00" * 10
HEIC = b"\x00\x00\x00\x18" + b"ftypheic" + b"\x00" * 10
MP4 = b"\x00\x00\x00\x18" + b"ftypisom" + b"\x00" * 10


def test_jpeg_wird_erkannt():
    assert bildart_erkennen(JPEG) == "jpeg"


def test_png_wird_erkannt():
    assert bildart_erkennen(PNG) == "png"


def test_webp_wird_erkannt():
    assert bildart_erkennen(WEBP) == "webp"


def test_heic_wird_erkannt():
    assert bildart_erkennen(HEIC) == "heic"


def test_text_ist_kein_bild():
    assert bildart_erkennen(b"hallo, das ist kein Bild") is None


def test_video_ist_kein_bild():
    assert bildart_erkennen(MP4) is None


def test_leere_daten_sind_kein_bild():
    assert bildart_erkennen(b"") is None


def test_dateiendungen():
    assert dateiendung("jpeg") == "jpg"
    assert dateiendung("png") == "png"
    assert dateiendung("webp") == "webp"
    assert dateiendung("heic") == "heic"


def test_gueltiges_foto_hat_keinen_fehler():
    assert foto_fehler(JPEG, 0) is None


def test_leere_datei_ist_ein_fehler():
    assert "leer" in foto_fehler(b"", 0).lower()


def test_falscher_dateityp_ist_ein_fehler():
    assert "Bild" in foto_fehler(b"hallo, das ist kein Bild", 0)


def test_zu_grosse_datei_ist_ein_fehler():
    gross = JPEG + b"0" * MAX_BYTES
    assert "gross" in foto_fehler(gross, 0).lower()


def test_datei_genau_am_limit_ist_erlaubt():
    daten = JPEG + b"0" * (MAX_BYTES - len(JPEG))
    assert len(daten) == MAX_BYTES
    assert foto_fehler(daten, 0) is None


def test_zu_viele_fotos_sind_ein_fehler():
    assert str(MAX_ANZAHL) in foto_fehler(JPEG, MAX_ANZAHL)


def test_letztes_erlaubtes_foto_geht_noch():
    assert foto_fehler(JPEG, MAX_ANZAHL - 1) is None