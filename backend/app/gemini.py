import httpx

from app.kosten import BUDGET_LIMIT, budget_aufgebraucht, kosten
from app.llm import BudgetFehler, LLMFehler, Verlauf

API_BASIS = "https://generativelanguage.googleapis.com/v1beta/models"
MAX_AUSGABE_TOKENS = 1024

ROLLEN = {"user": "user", "assistant": "model"}


def verlauf_zu_contents(verlauf: Verlauf) -> list[dict]:
    contents = []
    for eintrag in verlauf:
        rolle = ROLLEN[eintrag["role"]]
        text = eintrag["content"]
        if not contents and rolle != "user":
            continue  # der Verlauf muss mit einer Nutzernachricht beginnen
        if contents and contents[-1]["role"] == rolle:
            contents[-1]["parts"][0]["text"] += "\n" + text  # gleiche Rolle zusammenfassen
        else:
            contents.append({"role": rolle, "parts": [{"text": text}]})
    if not contents:
        raise ValueError("Verlauf enthaelt keine Nutzernachricht")
    return contents


def antwort_text(antwort: dict) -> str:
    kandidaten = antwort.get("candidates") or []
    if not kandidaten:
        raise LLMFehler("Gemini hat keine Antwort geliefert")
    teile = kandidaten[0].get("content", {}).get("parts", [])
    text = "".join(teil.get("text", "") for teil in teile)
    if not text.strip():
        raise LLMFehler("Gemini-Antwort ohne Text")
    return text


def nutzung_aus_antwort(antwort: dict) -> tuple[int, int]:
    nutzung = antwort.get("usageMetadata", {})
    eingabe = nutzung.get("promptTokenCount", 0)
    if "totalTokenCount" in nutzung:
        ausgabe = nutzung["totalTokenCount"] - eingabe
    else:
        ausgabe = nutzung.get("candidatesTokenCount", 0)
    return eingabe, ausgabe


def http_senden(url: str, header: dict, body: dict) -> dict:
    try:
        antwort = httpx.post(url, headers=header, json=body, timeout=30.0)
    except httpx.HTTPError as fehler:
        raise LLMFehler(f"Gemini nicht erreichbar: {fehler}") from fehler
    if antwort.status_code != 200:
        raise LLMFehler(f"Gemini-Fehler {antwort.status_code}")
    return antwort.json()


class GeminiLLM:
    def __init__(
        self,
        api_key,
        modell,
        summe_laden,
        nutzung_speichern,
        sende=http_senden,
        budget_limit=BUDGET_LIMIT,
        max_nachrichten=None,
    ):
        self.api_key = api_key
        self.modell = modell
        self.summe_laden = summe_laden
        self.nutzung_speichern = nutzung_speichern
        self.sende = sende
        self.budget_limit = budget_limit
        # None: ganzer Verlauf; sonst nur die letzten n Nachrichten
        self.max_nachrichten = max_nachrichten

    def antwort_erzeugen(
        self, verlauf: Verlauf, systemanweisung: str | None = None, als_json: bool = False
    ) -> str:
        if self.max_nachrichten:
            verlauf = verlauf[-self.max_nachrichten :]
        contents = verlauf_zu_contents(verlauf)
        if budget_aufgebraucht(self.summe_laden(), self.budget_limit):
            raise BudgetFehler("Kostenlimit erreicht")
        url = f"{API_BASIS}/{self.modell}:generateContent"
        header = {"x-goog-api-key": self.api_key, "Content-Type": "application/json"}
        konfiguration = {"maxOutputTokens": MAX_AUSGABE_TOKENS}
        if als_json:
            konfiguration["responseMimeType"] = "application/json"
        body = {"contents": contents, "generationConfig": konfiguration}
        if systemanweisung:
            body["system_instruction"] = {"parts": [{"text": systemanweisung}]}
        antwort = self.sende(url, header, body)
        eingabe, ausgabe = nutzung_aus_antwort(antwort)
        self.nutzung_speichern(self.modell, eingabe, ausgabe, kosten(eingabe, ausgabe))
        return antwort_text(antwort)