// Gemeinsame Hilfsfunktionen für Fehlermeldungen (früher in App, Fotos und Standort doppelt)

export function fehlerText(e) {
  if (e instanceof TypeError) {
    return 'Der Server ist nicht erreichbar. Bitte versuche es später erneut.'
  }
  return e.message
}

export async function serverFehler(antwort, standard) {
  const daten = await antwort.json().catch(() => ({}))
  if (typeof daten.detail === 'string') {
    return new Error(daten.detail)
  }
  return new Error(standard)
}