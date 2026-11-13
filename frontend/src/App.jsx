import { useState } from 'react'

const API = 'http://127.0.0.1:8000'

function App() {
  const [token, setToken] = useState(null)
  const [fehler, setFehler] = useState(null)

  async function sessionStarten() {
    try {
      const antwort = await fetch(`${API}/sessions`, { method: 'POST' })
      if (!antwort.ok) {
        throw new Error('Status ' + antwort.status)
      }
      const daten = await antwort.json()
      setToken(daten.session_token)
      setFehler(null)
    } catch (e) {
      setFehler(e.message)
    }
  }

  return (
    <main>
      <h1>Starboxx Scout</h1>
      <button onClick={sessionStarten}>Start</button>
      {token && <p>Token: {token}</p>}
      {fehler && <p>Fehler: {fehler}</p>}
    </main>
  )
}

export default App