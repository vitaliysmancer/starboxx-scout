import { useState } from 'react'
import './Standort.css'

function fehlerText(e) {
  if (e instanceof TypeError) {
    return 'Der Server ist nicht erreichbar. Bitte versuche es später erneut.'
  }
  return e.message
}

async function serverFehler(antwort, standard) {
  const daten = await antwort.json().catch(() => ({}))
  if (typeof daten.detail === 'string') {
    return new Error(daten.detail)
  }
  return new Error(standard)
}

function positionHolen() {
  return new Promise((resolve, reject) => {
    navigator.geolocation.getCurrentPosition(resolve, reject, {
      timeout: 10000,
      maximumAge: 60000,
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

function Standort({ api, token }) {
  const [gespeichert, setGespeichert] = useState(false)
  const [laeuft, setLaeuft] = useState(false)
  const [fehler, setFehler] = useState(null)

  async function teilen() {
    setFehler(null)
    setLaeuft(true)
    try {
      const position = await positionHolen()
      const antwort = await fetch(`${api}/sessions/${token}/standort`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          breitengrad: position.coords.latitude,
          laengengrad: position.coords.longitude,
          genauigkeit_m: position.coords.accuracy,
        }),
      })
      if (!antwort.ok) {
        throw await serverFehler(antwort, 'Der Standort konnte nicht gespeichert werden')
      }
      setGespeichert(true)
    } catch (e) {
      setFehler(standortFehlerText(e))
    } finally {
      setLaeuft(false)
    }
  }

  async function entfernen() {
    setFehler(null)
    setLaeuft(true)
    try {
      const antwort = await fetch(`${api}/sessions/${token}/standort`, {
        method: 'DELETE',
      })
      if (!antwort.ok) {
        throw await serverFehler(antwort, 'Der Standort konnte nicht entfernt werden')
      }
      setGespeichert(false)
    } catch (e) {
      setFehler(fehlerText(e))
    } finally {
      setLaeuft(false)
    }
  }

  if (!('geolocation' in navigator)) {
    return null
  }

  return (
    <section className="standort">
      <h3>Standort teilen (freiwillig)</h3>
      <p>
        Wir speichern nur einen ungefähren Standort (auf etwa 100 Meter gerundet), keine
        genaue Adresse. Dein Browser fragt dich vorher um Erlaubnis.
      </p>

      {!gespeichert && (
        <div className="zeile">
          <button className="btn" onClick={teilen} disabled={laeuft}>
            Standort teilen
          </button>
        </div>
      )}

      {gespeichert && (
        <div className="zeile">
          <span className="standort-status">Standort gespeichert.</span>
          <button className="btn btn-zweit" onClick={entfernen} disabled={laeuft}>
            Entfernen
          </button>
        </div>
      )}

      {laeuft && <p className="klein">Bitte warten…</p>}

      {fehler && (
        <p className="fehler" role="alert">
          Fehler: {fehler}
        </p>
      )}
    </section>
  )
}

export default Standort