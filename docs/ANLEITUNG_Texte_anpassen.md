# Starboxx Scout: Fragen und Texte anpassen

Diese Anleitung zeigt, wo du die Formulierungen von Scout ändern kannst, ohne die Programmlogik anzufassen.

## 1. Wie Scout Fragen stellt

Scout arbeitet pro Nachricht in zwei Schritten:

1. Die KI (Gemini) liest die Nachricht der Person und liefert die erkannten Angaben.
2. Das Programm prüft und speichert die Angaben, bestimmt die nächsten offenen Felder und lässt die KI eine kurze Antwort mit höchstens zwei Fragen formulieren.

Welche Felder gefragt werden und in welcher Reihenfolge, steht im Schema (`feldschema.json`). Wie Scout klingt, steht in den Anweisungen (`anweisung.py`).

## 2. Wo steht was

| Was du ändern willst | Datei | Stelle |
|---|---|---|
| Rolle und Grundton von Scout | `backend/app/anweisung.py` | `DIALOG_ROLLE` |
| Begrüßung am Anfang | `backend/app/anweisung.py` | `DIALOG_BEGRUESSUNG` |
| Ton der Antworten (kurzer Kommentar, was zu vermeiden ist) | `backend/app/anweisung.py` | `DIALOG_KOMMENTAR` |
| Wie die Fragen gestellt werden | `backend/app/anweisung.py` | `DIALOG_FRAGEN` |
| Erklärung für einzelne Fragen (zum Beispiel Wohnort, Sprachen) | `backend/app/anweisung.py` | `FRAGE_HINWEISE`, ein Eintrag pro Feld |
| Anmeldung für ein Kind | `backend/app/anweisung.py` | `DIALOG_KIND` |
| Text, wenn alle Pflichtangaben da sind | `backend/app/anweisung.py` | `DIALOG_ENDE` |
| Text in der Vertiefung (Ergänzungen nach den Pflichtangaben) | `backend/app/anweisung.py` | `DIALOG_VERTIEFUNG` |
| Bezeichnung eines Feldes | `backend/app/feldschema.json` | `label_de` des Feldes |
| Reihenfolge der Fragen | `backend/app/feldschema.json` | Reihenfolge der Felder in `fields` |
| Datenschutztext und Willkommensseite | `frontend/src/App.jsx` | Abschnitte „Willkommen“ und „Datenschutz“ |

## 3. So gehst du vor

1. Ändere nur den Text in den Anführungszeichen. Lass Klammern, Anführungszeichen und Kommas stehen.
2. Schreibe kurze, klare Sätze. Jede Anweisung ist ein Satz an die KI, zum Beispiel „Frage freundlich, ob noch etwas ergänzt werden soll.“
3. Für eine einzelne Frage nutzt du `FRAGE_HINWEISE`. Dort steht pro Feld, was gemeint ist und wie die KI es nicht formulieren soll. Der Schlüssel links ist die `field_id` aus dem Schema.
4. Teste jede Änderung mit ein oder zwei Beispielgesprächen auf https://scout.starboxx.eu, bevor du weitere Texte änderst.

## 4. Wichtige Regeln

- Die KI darf keine Auswahlmöglichkeiten und keine Prozentzahlen nennen. Das übernimmt die Oberfläche.
- Die KI macht keine Versprechen zu Aufträgen oder Chancen und erfindet keine Fakten.
- Bei Feldern mit Auswahl (zum Beispiel Haarfarbe, Land) erscheinen Schaltflächen oder eine Liste. Die Frage selbst bleibt kurz.
- Feldnamen (`field_id`) und Typen im Schema nicht ändern. Sie hängen an der Datenbank. Nur `label_de` ist frei änderbar.

## 5. Automatische Tests

Einige Regeln sind durch Tests abgesichert (zum Beispiel `test_dialogtexte.py` und `test_anweisung_streng.py`). Sie prüfen unter anderem, dass die Sprachfelder nicht „Sprache 1“ oder „Sprache 2“ sagen und dass bestimmte Hinweise vorhanden sind.

- Wird ein Test rot, hat deine Änderung eine dieser Regeln berührt.
- Dann entweder den Text anpassen oder mir kurz Bescheid geben. Dann ändern wir Text und Test gemeinsam.

## 6. Änderungen live schalten

Änderungen an Texten gehen erst nach einem neuen Build live. Schick mir deine Änderung (die Datei oder die Textstelle) oder sag mir, was anders klingen soll. Ich baue sie ein, lasse die Tests laufen und schalte sie frei.

Hinweis zum Browser: Nach einer Änderung an der Oberfläche kann es helfen, die Seite im Inkognito-Fenster zu öffnen, weil sonst der alte Stand aus dem Cache erscheint.
