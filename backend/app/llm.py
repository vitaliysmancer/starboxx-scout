from typing import Protocol

Verlauf = list[dict[str, str]]  # [{"role": "user", "content": "..."}, ...]

STANDARD_ANTWORTEN = ["Hallo! Wie kann ich dir helfen?"]


class LLMFehler(Exception):
    """Die KI ist nicht erreichbar oder hat einen Fehler gemeldet."""


class BudgetFehler(LLMFehler):
    """Das Kostenlimit ist erreicht; es geht keine Anfrage mehr an die KI."""


class LLM(Protocol):
    """Gemeinsame Schnittstelle: jede KI (Mock, Gemini) hat diese Methode."""

    def antwort_erzeugen(self, verlauf: Verlauf) -> str: ...


class MockLLM:
    """Falsche KI für Tests und Entwicklung: keine Kosten, kein Internet."""

    def __init__(self, antworten: list[str] | None = None, ausfall: bool = False) -> None:
        self.antworten = list(antworten) if antworten else list(STANDARD_ANTWORTEN)
        self.ausfall = ausfall            # True = die KI "fällt aus" (für Tests)
        self.aufrufe: list[Verlauf] = []  # jeder Verlauf, den wir bekommen haben
        self._stelle = 0                  # Index der nächsten Antwort

    def antwort_erzeugen(self, verlauf: Verlauf) -> str:
        if not verlauf:
            raise ValueError("Verlauf darf nicht leer sein")
        if self.ausfall:
            raise LLMFehler("Mock-KI ist ausgefallen")
        self.aufrufe.append(list(verlauf))  # Kopie, damit spätere Änderungen nichts verfälschen
        antwort = self.antworten[self._stelle]
        if self._stelle < len(self.antworten) - 1:
            self._stelle += 1  # nach der letzten Antwort bleibt der Index stehen
        return antwort


def get_llm(anbieter: str, api_key: str = "", modell: str = "") -> LLM:
    """Wählt die KI nach Namen (aus der Einstellung LLM_ANBIETER)."""
    name = (anbieter or "").strip().lower()
    if name in ("", "mock"):
        return MockLLM()
    if name == "gemini":
        if not api_key:
            raise ValueError("GEMINI_API_KEY fehlt")
        # lokale Importe: nur hier werden Datenbank und Gemini gebraucht
        from app.gemini import GeminiLLM
        from app.session_db import kosten_summe, nutzung_speichern

        return GeminiLLM(api_key, modell, kosten_summe, nutzung_speichern)
    raise ValueError(f"Unbekannter Anbieter: {anbieter}")