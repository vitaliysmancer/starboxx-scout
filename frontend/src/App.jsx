import { useState } from 'react'

const API = 'http://127.0.0.1:8000'

function App() {
  const [token, setToken] = useState(null)
  const [frage, setFrage] = useState(null)
  const [eingabe, setEingabe] = useState('')
  const [fehler, setFehler] = useState(null)

  async function frageLaden(sessionToken) {
    const antwort = await fetch(`${API}/sessions/${sessionToken}/fortsetzen`)
    if (!antwort.ok) {
      throw new Error('Status ' + antwort.status)
    }
    const daten = await antwort.json()
    setFrage(daten)
  }

  async function sessionStarten() {
    try {
      const antwort = await fetch(`${API}/sessions`, { method: 'POST' })
      if (!antwort.ok) {
        throw new Error('Status ' + antwort.status)
      }
      const daten = await antwort.json()
      setToken(daten.session_token)
      await frageLaden(daten.session_token)
      setFehler(null)
    } catch (e) {
      setFehler(e.message)
    }
  }

  async function antwortSenden(wert) {
    try {
      const antwort = await fetch(`${API}/sessions/${token}/antworten`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ field_id: frage.field_id, wert: wert }),
      })
      if (!antwort.ok) {
        const daten = await antwort.json()
        throw new Error(daten.detail)
      }
      setEingabe('')
      await frageLaden(token)
      setFehler(null)
    } catch (e) {
      setFehler(e.message)
    }
  }

  function wertAusEingabe() {
    if (frage.typ === 'integer' || frage.typ === 'number') {
      return Number(eingabe)
    }
    return eingabe
  }

  return (
    <main>
      <h1>Starboxx Scout</h1>
      <button onClick={sessionStarten}>Start</button>
      {token && <p>Token: {token}</p>}

      {frage && !frage.fertig && (
        <section>
          <p>Frage: {frage.label}</p>
          {frage.optionen ? (
            frage.optionen.map((o) => (
              <button key={o.id} onClick={() => antwortSenden(o.id)}>
                {o.label}
              </button>
            ))
          ) : (
            <>
              <input value={eingabe} onChange={(e) => setEingabe(e.target.value)} />
              <button onClick={() => antwortSenden(wertAusEingabe())}>Senden</button>
            </>
          )}
        </section>
      )}

      {frage && frage.fertig && <p>Fertig!</p>}
      {fehler && <p>Fehler: {fehler}</p>}
    </main>
  )
}

export default App