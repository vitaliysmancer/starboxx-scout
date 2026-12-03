# Starboxx Scout

Hybrider, KI-gestützter Onboarding-Assistent für die Kartei einer Castingagentur.
Bewerber:innen (oder Eltern für ihre Kinder) legen in einem kurzen Chat ein Profil ("Sedcard") an, per Text, Diktat oder Auswahlfeldern.

Abschlussprojekt der Umschulung zum Fachinformatiker für Anwendungsentwicklung (IHK).

## Idee

Ein reiner KI-Chat ist unzuverlässig, ein klassisches Formular ist lang und unpersönlich. Scout verbindet beides:

- **Gemini** versteht freie Antworten und formuliert Antworten und Rückfragen.
- **Der Code** entscheidet, welches Feld als Nächstes gefragt wird (Schema `feldschema.json`, 44 Felder), validiert alle Werte und schreibt in die Datenbank.
- Gemini schreibt **nie** direkt in die Datenbank.

Pro Textnachricht gibt es zwei Gemini-Aufrufe: erst die Extraktion (JSON), dann die Antwort.

## Funktionen

- Mobile-first Chat mit Auswahlfeldern (Chips), Texteingabe und Diktat (Web Speech API, nur Desktop)
- Live-Vorschau des Profils ("Sedcard") mit Fortschritt in Prozent
- Alterslogik inkl. Zusicherung der Eltern bei Minderjährigen
- Adressvorschlag über Standort (Nominatim / OpenStreetMap)
- Vertiefung: optionale Zusatzfragen nach Abschluss
- Foto-Upload (bis zu 5 Fotos, freiwillig)
- Fortsetzen einer Sitzung im selben Browser
- Schutzmechanismen: Nachrichtenlimit pro Sitzung, Kostenbudget, Längenbegrenzung, Fehlermeldung bei nicht erreichbarer KI

## Architektur

| Schicht | Technik |
|---|---|
| Frontend | React + Vite |
| Backend | Python, FastAPI |
| Datenbank | MariaDB |
| KI | Google Gemini |
| Betrieb | Docker Compose, Caddy (HTTPS, Basic Auth), VPS |

Wichtige Backend-Module (`backend/app/`): `zustand` (Gesprächszustand), `regeln` (Fachregeln), `validation` (Prüfung der Eingaben), `extraktion` (KI-Extraktion), `vertiefung`, `adresse`, `standort`, `alter`, `kosten`, `session_db`, `main`.

## Lokal starten

Voraussetzungen: Docker und Docker Compose.

1. `.env.example` nach `.env` kopieren und eigene Werte eintragen (Datenbankzugang, Passwörter ändern).
2. Sprachmodell wählen: `LLM_ANBIETER=mock` läuft ohne echtes Modell (für Entwicklung und Tests). Für Gemini `GEMINI_API_KEY` und `GEMINI_MODEL` eintragen und den Anbieter entsprechend umstellen.
3. `docker compose up --build`

Die `.env` wird **nicht** versioniert. Die Datenbank wird beim ersten Start aus `db/` (Schema, Referenzdaten) aufgebaut.

Texte und Fragen des Dialogs lassen sich ohne Codeänderung anpassen, siehe `docs/ANLEITUNG_Texte_anpassen.md`.

## Tests

- Backend: `pytest`
- Manuelle Tests: Testplan T01–T18 (siehe Projektdokumentation)

## Bekannte Einschränkungen

- Die Einwilligung (Datenschutz) wird derzeit nur durch die Oberfläche erzwungen, nicht serverseitig.
- Die KI kann Anweisungen in Nutzereingaben fälschlich bestätigen. Der Datenbankzustand bleibt dabei unverändert.
- PLZ werden nicht geprüft; Diktat funktioniert nur auf dem Desktop.
- Sicherheits-Header und Cache-Regeln sind noch nicht vollständig gesetzt.

## Hinweis zur KI-Nutzung

Teile des Codes und der Dokumentation sind mit KI-Unterstützung entstanden (Claude). Die Module wurden anschließend von mir geprüft und überarbeitet. Die genaue Aufteilung steht in der Projektdokumentation.

## Datenschutz

Nachrichten werden zur Auswertung an Google Gemini gesendet. Koordinaten für den Adressvorschlag gehen kurz an Nominatim und werden nicht gespeichert. Im Repository liegen keine echten Personendaten.

## Autor

Vitali Smancer
