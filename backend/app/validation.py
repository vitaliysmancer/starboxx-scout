import re
from datetime import date, datetime

import phonenumbers

# Standardregion für Nummern ohne Ländervorwahl (z. B. 0170 1234567)
TELEFON_REGION = "DE"

# lokaler Teil: Buchstaben, Ziffern und die üblichen Sonderzeichen
# Domain: Teile aus Buchstaben/Ziffern/Bindestrich (nicht am Rand), Endung nur Buchstaben
_EMAIL = re.compile(
    r"[\w.!#$%&'*+/=?^`{|}~-]+"
    r"@"
    r"(?:[^\W_](?:(?:[^\W_]|-)*[^\W_])?\.)+"
    r"[^\W\d_]{2,}"
)
EMAIL_MAX_LAENGE = 254
EMAIL_LOKAL_MAX_LAENGE = 64


def validate_value(field: dict, value) -> str | None:
    """None = Wert ist in Ordnung, sonst Fehlermeldung auf Deutsch."""
    t = field["type"]
    if t == "date":
        return _check_date(field, value)
    if t in ("integer", "number"):
        return _check_number(field, value)
    if t == "text":
        return _check_text(field, value)
    if t == "single_choice":
        return _check_choice(field, value)
    if t == "multi_choice":
        return _check_multi(field, value)
    if t == "phone":
        return _check_phone(value)
    if t == "email":
        return _check_email(value)
    if t == "boolean":
        return _check_boolean(value)
    if t == "timestamp":
        return _check_timestamp(value)
    return None  # andere Typen kommen später


def _check_date(field: dict, value) -> str | None:
    try:
        d = datetime.strptime(value, "%d.%m.%Y").date()
    except (ValueError, TypeError):
        return "Bitte Datum im Format TT.MM.JJJJ angeben."

    minimum = date.fromisoformat(field["min"])
    if d < minimum:
        return "Das Datum liegt zu weit in der Vergangenheit."

    if d > date.today():
        return "Das Datum darf nicht in der Zukunft liegen."

    return None


def _check_number(field: dict, value) -> str | None:
    # True/False sind in Python auch int -> ausschließen
    if isinstance(value, bool):
        return "Bitte eine Zahl angeben."

    if field["type"] == "integer":
        erlaubt = (int,)
    else:
        erlaubt = (int, float)

    if not isinstance(value, erlaubt):
        return "Bitte eine Zahl angeben."

    minimum = field.get("min")
    maximum = field.get("max")

    if minimum is not None and value < minimum:
        return f"Der Wert muss mindestens {minimum} sein."
    if maximum is not None and value > maximum:
        return f"Der Wert darf höchstens {maximum} sein."

    return None


def _check_text(field: dict, value) -> str | None:
    if not isinstance(value, str):
        return "Bitte einen Text angeben."

    maximum = field.get("max_length")
    if maximum is not None and len(value) > maximum:
        return f"Der Text darf höchstens {maximum} Zeichen lang sein."

    muster = field.get("pattern")
    if muster is not None and not re.fullmatch(muster, value):
        return field.get("pattern_fehler", "Bitte das vorgegebene Format verwenden.")

    return None


def _check_choice(field: dict, value) -> str | None:
    optionen = field.get("options")
    if not optionen:
        return None  # Werte kommen aus der DB, später

    erlaubt = {o["value"] for o in optionen}
    if value not in erlaubt:
        return "Bitte einen der vorgegebenen Werte wählen."

    return None


def _check_multi(field: dict, value) -> str | None:
    if not isinstance(value, list):
        return "Bitte eine Liste von Werten angeben."

    for item in value:
        fehler = _check_choice(field, item)
        if fehler:
            return fehler

    return None


def _check_phone(value) -> str | None:
    if not isinstance(value, str):
        return "Bitte eine Telefonnummer angeben."

    fehler = "Bitte eine gültige Telefonnummer angeben."

    # Buchstaben ("0170 ABCDEFG") würde die Bibliothek als Wunschnummer umrechnen
    if re.search(r"[^\W\d_]", value):
        return fehler

    try:
        nummer = phonenumbers.parse(value, TELEFON_REGION)
    except phonenumbers.NumberParseException:
        return fehler

    if not phonenumbers.is_valid_number(nummer):
        return fehler

    return None


def _check_email(value) -> str | None:
    if not isinstance(value, str):
        return "Bitte eine E-Mail-Adresse angeben."

    fehler = "Bitte eine gültige E-Mail-Adresse angeben."
    adresse = value.strip()

    if len(adresse) > EMAIL_MAX_LAENGE or not _EMAIL.fullmatch(adresse):
        return fehler

    lokal = adresse.rsplit("@", 1)[0]
    if len(lokal) > EMAIL_LOKAL_MAX_LAENGE:
        return fehler
    if lokal.startswith(".") or lokal.endswith(".") or ".." in lokal:
        return fehler

    return None


def _check_boolean(value) -> str | None:
    if not isinstance(value, bool):
        return "Bitte Ja oder Nein angeben."

    return None


def _check_timestamp(value) -> str | None:
    try:
        datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return "Bitte einen Zeitpunkt im Format JJJJ-MM-TTThh:mm:ss angeben."

    return None