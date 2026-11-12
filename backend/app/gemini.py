from app.llm import LLMFehler, Verlauf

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