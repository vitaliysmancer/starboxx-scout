from typing import Protocol

Verlauf = list[dict[str, str]]  # [{"role": "user", "content": "..."}, ...]

STANDARD_ANTWORTEN = ["Hallo! Wie kann ich dir helfen?"]


class LLM(Protocol):
    """Gemeinsame Schnittstelle: jede KI (Mock, Gemini) hat diese Methode."""

    def antwort_erzeugen(self, verlauf: Verlauf) -> str: ...


class MockLLM:
    """Falsche KI für Tests und Entwicklung: keine Kosten, kein Internet."""

    def __init__(self, antworten: list[str] | None = None) -> None:
        self.antworten = list(antworten) if antworten else list(STANDARD_ANTWORTEN)
        self.aufrufe: list[Verlauf] = []  # jeder Verlauf, den wir bekommen haben
        self._stelle = 0                  # Index der nächsten Antwort

    def antwort_erzeugen(self, verlauf: Verlauf) -> str:
        if not verlauf:
            raise ValueError("Verlauf darf nicht leer sein")
        self.aufrufe.append(list(verlauf))  # Kopie, damit spätere Änderungen nichts verfälschen
        antwort = self.antworten[self._stelle]
        if self._stelle < len(self.antworten) - 1:
            self._stelle += 1  # nach der letzten Antwort bleibt der Index stehen
        return antwort


def get_llm(anbieter: str) -> LLM:
    """Wählt die KI nach Namen. Gemini kommt am 13.11. dazu."""
    if anbieter == "mock":
        return MockLLM()
    raise ValueError(f"Unbekannter Anbieter: {anbieter}")