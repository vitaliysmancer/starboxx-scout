from datetime import date


def alter_in_jahren(geburtsdatum: date, heute: date) -> int:
    alter = heute.year - geburtsdatum.year
    if (heute.month, heute.day) < (geburtsdatum.month, geburtsdatum.day):
        alter -= 1
    return alter


def ist_ab_18(geburtsdatum: date, heute: date) -> bool:
    return alter_in_jahren(geburtsdatum, heute) >= 18