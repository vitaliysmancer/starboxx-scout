from typing import Protocol

Verlauf = list[dict[str, str]]

STANDARD_ANTWORTEN = ["Hallo! Wie kann ich dir helfen?"]

# Die KI sieht pro Anfrage nur die letzte Nachricht: Aufgabe und Daten stehen
# vollständig in der Systemanweisung, ältere Nachrichten lenken sie nur ab.
KI_VERLAUF_MAX = 1


class LLMFehler(Exception):
    """Die KI ist nicht erreichbar oder hat einen Fehler gemeldet."""


class BudgetFehler(LLMFehler):
    """Das Kostenlimit ist erreicht; es geht keine Anfrage mehr an die KI."""


class LLM(Protocol):
    def antwort_erzeugen(
        self, verlauf: Verlauf, systemanweisung: str | None = None, als_json: bool = False
    ) -> str: ...


class MockLLM:
    def __init__(self, antworten=None, ausfall=False):
        self.antworten = list(antworten) if antworten else list(STANDARD_ANTWORTEN)
        self.ausfall = ausfall
        self.aufrufe = []
        self.anweisungen = []
        self.json_modi = []
        self._stelle = 0

    def antwort_erzeugen(self, verlauf, systemanweisung=None, als_json=False):
        if not verlauf:
            raise ValueError("Verlauf ist leer")
        if self.ausfall:
            raise LLMFehler("Mock-Ausfall")
        self.aufrufe.append(verlauf)
        self.anweisungen.append(systemanweisung)
        self.json_modi.append(als_json)
        index = min(self._stelle, len(self.antworten) - 1)
        self._stelle += 1
        return self.antworten[index]


def get_llm(anbieter: str, api_key: str = "", modell: str = "") -> LLM:
    name = (anbieter or "").strip().lower()
    if name in ("", "mock"):
        return MockLLM()
    if name == "gemini":
        if not api_key:
            raise ValueError("GEMINI_API_KEY fehlt")
        from app.gemini import GeminiLLM
        from app.session_db import kosten_summe, nutzung_speichern

        return GeminiLLM(
            api_key,
            modell,
            kosten_summe,
            nutzung_speichern,
            max_nachrichten=KI_VERLAUF_MAX,
        )
    raise ValueError(f"Unbekannter Anbieter: {anbieter}")