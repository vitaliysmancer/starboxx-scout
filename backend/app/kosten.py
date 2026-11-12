PREIS_EINGABE_PRO_MIO = 0.25  # USD je 1 Mio Eingabe-Tokens (gemini-3.1-flash-lite)
PREIS_AUSGABE_PRO_MIO = 1.50  # USD je 1 Mio Ausgabe-Tokens (inkl. Denk-Tokens)
BUDGET_LIMIT = 8.0            # eigene Sperre; hartes Limit beim Anbieter: 10 €


def kosten(eingabe_tokens: int, ausgabe_tokens: int) -> float:
    if eingabe_tokens < 0 or ausgabe_tokens < 0:
        raise ValueError("Tokenzahl darf nicht negativ sein")
    return (
        eingabe_tokens * PREIS_EINGABE_PRO_MIO
        + ausgabe_tokens * PREIS_AUSGABE_PRO_MIO
    ) / 1_000_000


def budget_aufgebraucht(summe: float, limit: float) -> bool:
    return summe >= limit