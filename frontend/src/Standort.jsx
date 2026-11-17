import { useState } from 'react'
import { serverFehler, fehlerText } from './fehler.js'
import './Standort.css'

function positionHolen() {
  return new Promise((resolve, reject) => {
    navigator.geolocation.getCurrentPosition(resolve, reject, {
      enableHighAccuracy: true,
      timeout: 15000,
      maximumAge: 0,
    })
  })
}

function standortFehlerText(e) {
  // Fehler des Browsers haben einen Zahlencode: 1 = verweigert, 2 = nicht verfügbar, 3 = Zeitüberschreitung
  if (e && typeof e.code === 'number') {
    if (e.code === 1) {
      return 'Der Standort wurde nicht freigegeben.'
    }
    if (e.code === 3) {
      return 'Die Standortabfrage hat zu lange gedauert.'
    }
    return 'Der Standort ist gerade nicht verfügbar.'
  }
  return fehlerText(e)
}

function adressText(vorschlag) {
  // ein Satz, aus dem der Scout Wohnort und Straße lesen kann
  const strasse = vorschlag.strasse_hausnummer
  if (vorschlag.ort && strasse) {
    return `Ich wohne in ${vorschlag.ort}, ${strasse}`
  }
  if (vorschlag.ort) {
    return `Ich wohne in ${vorschlag.ort}`
  }
  return strasse || ''
}

function Standort({ api, token, onAdresse }) {
  const [laeuft, setLaeuft] = useState(false)
  const [meldung, setMeldung] = useState(null)

  async function verwenden() {
    setMeldung(null)
    setLaeuft(true)
    try {
      const position = await positionHolen()
      const antwort = await fetch(`${api}/sessions/${token}/adresse-vorschlag`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          breitengrad: position.coords.latitude,
          laengengrad: position.coords.longitude,
        }),
      })
      if (!antwort.ok) {
        throw await serverFehler(antwort, 'Die Adresse konnte nicht ermittelt werden')
      }
      const daten = await antwort.json()
      const text = daten.vorschlag ? adressText(daten.vorschlag) : ''
      if (!text) {
        setMeldung({
          text: 'Zu deinem Standort wurde keine Adresse gefunden. Bitte gib sie selbst ein.',
          fehler: true,
        })
        return
      }
      onAdresse(text)
      setMeldung({
        text: 'Adresse gefunden. Bitte prüfe sie im Eingabefeld und bestätige mit „Senden“.',
        fehler: false,
      })
    } catch (e) {
      setMeldung({ text: standortFehlerText(e), fehler: true })
    } finally {
      setLaeuft(false)
    }
  }

  if (!('geolocation' in navigator)) {
    return null
  }

  return (
    <div className="standort">
      <button type="button" className="btn btn-zweit" onClick={verwenden} disabled={laeuft}>
        {laeuft ? 'Standort wird ermittelt…' : 'Standort verwenden'}
      </button>
      <p className="klein">
        Dein Standort wird einmal an einen Adressdienst geschickt und nicht gespeichert.{' '}
        <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">
          © OpenStreetMap-Mitwirkende
        </a>
      </p>
      {meldung && (
        <p className={meldung.fehler ? 'fehler' : 'klein'} role="status">
          {meldung.text}
        </p>
      )}
    </div>
  )
}

export default Standort