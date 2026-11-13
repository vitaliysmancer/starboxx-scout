import { useState, useEffect } from 'react'

const API = 'http://127.0.0.1:8000'
const PLATTFORMEN = ['Instagram', 'TikTok', 'YouTube', 'LinkedIn', 'Facebook']
const HINWEIS_TEXTE = {
  bmi_pruefen:
    'Deine Angaben zu Größe und Gewicht wirken ungewöhnlich. Bitte prüfe sie noch einmal.',
}

function fehlerText(e) {
  if (e instanceof TypeError) {
    return 'Der Server ist nicht erreichbar. Bitte versuche es später erneut.'
  }
  return e.message
}

function Hinweise({ hinweise }) {
  const texte = (hinweise || []).map((h) => HINWEIS_TEXTE[h]).filter(Boolean)
  if (texte.length === 0) {
    return null
  }
  return (
    <ul>
      {texte.map((t) => (
        <li key={t}>{t}</li>
      ))}
    </ul>
  )
}

function App() {
  const [token, setToken] = useState(null)
  const [einwilligung, setEinwilligung] = useState(false)
  const [frage, setFrage] = useState(null)
  const [eingabe, setEingabe] = useState('')
  const [auswahl, setAuswahl] = useState([])
  const [optionenListe, setOptionenListe] = useState([])
  const [gewaehlt, setGewaehlt] = useState('')
  const [plattform, setPlattform] = useState(PLATTFORMEN[0])
  const [profilname, setProfilname] = useState('')
  const [konten, setKonten] = useState([])
  const [fehler, setFehler] = useState(null)

  useEffect(() => {
    async function optionenLaden() {
      try {
        const antwort = await fetch(`${API}/optionen/${frage.optionen_quelle}`)
        if (!antwort.ok) {
          throw new Error('Status ' + antwort.status)
        }
        const daten = await antwort.json()
        setOptionenListe(daten.optionen)
      } catch (e) {
        setFehler(fehlerText(e))
      }
    }
    if (frage && frage.optionen_quelle) {
      optionenLaden()
    }
  }, [frage])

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
      setEinwilligung(false)
      setFrage(null)
      setFehler(null)
    } catch (e) {
      setFehler(fehlerText(e))
    }
  }

  async function einwilligungSenden() {
    try {
      const antwort = await fetch(`${API}/sessions/${token}/einwilligung`, {
        method: 'POST',
      })
      if (!antwort.ok) {
        throw new Error('Status ' + antwort.status)
      }
      setEinwilligung(true)
      await frageLaden(token)
      setFehler(null)
    } catch (e) {
      setFehler(fehlerText(e))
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
        if (typeof daten.detail === 'string') {
          throw new Error(daten.detail)
        }
        throw new Error('Ungültige Eingabe')
      }
      setEingabe('')
      setAuswahl([])
      setGewaehlt('')
      setPlattform(PLATTFORMEN[0])
      setProfilname('')
      setKonten([])
      await frageLaden(token)
      setFehler(null)
    } catch (e) {
      setFehler(fehlerText(e))
    }
  }

  function wertAusEingabe() {
    if (frage.typ === 'integer' || frage.typ === 'number') {
      return Number(eingabe)
    }
    return eingabe
  }

  function auswahlUmschalten(id) {
    if (auswahl.includes(id)) {
      setAuswahl(auswahl.filter((x) => x !== id))
    } else {
      setAuswahl([...auswahl, id])
    }
  }

  function kontoHinzufuegen() {
    const name = profilname.trim()
    if (!name) {
      return
    }
    setKonten([...konten, { plattform: plattform, profilname: name }])
    setProfilname('')
  }

  const istSocialMedia = frage && frage.field_id === 'social_media'

  return (
    <main>
      <h1>Starboxx Scout</h1>
      {!token && <button onClick={sessionStarten}>Start</button>}

      {token && !einwilligung && (
        <section>
          <h2>Datenschutz</h2>
          <p>
            Für deine Anmeldung bei Starboxx speichern wir die Angaben, die du in diesem
            Gespräch machst. Du kannst jede Frage beantworten oder, wenn sie freiwillig
            ist, überspringen.
          </p>
          <button onClick={einwilligungSenden}>Ich stimme zu</button>
        </section>
      )}

      {frage && !frage.fertig && !frage.gesperrt && (
        <section>
          <Hinweise hinweise={frage.hinweise} />
          <p>Frage: {frage.label}</p>

          {istSocialMedia && (
            <>
              <select value={plattform} onChange={(e) => setPlattform(e.target.value)}>
                {PLATTFORMEN.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </select>
              <input
                value={profilname}
                onChange={(e) => setProfilname(e.target.value)}
                placeholder="Profilname"
              />
              <button onClick={kontoHinzufuegen}>Hinzufügen</button>
              <ul>
                {konten.map((k, i) => (
                  <li key={i}>
                    {k.plattform}: {k.profilname}
                  </li>
                ))}
              </ul>
              <button onClick={() => antwortSenden(konten)} disabled={konten.length === 0}>
                Senden
              </button>
            </>
          )}

          {!istSocialMedia && frage.typ === 'multi_choice' && frage.optionen && (
            <>
              {frage.optionen.map((o) => (
                <button key={o.id} onClick={() => auswahlUmschalten(o.id)}>
                  {auswahl.includes(o.id) ? '✓ ' : ''}
                  {o.label}
                </button>
              ))}
              <button onClick={() => antwortSenden(auswahl)}>Senden</button>
            </>
          )}

          {!istSocialMedia && frage.typ !== 'multi_choice' && frage.optionen && (
            frage.optionen.map((o) => (
              <button key={o.id} onClick={() => antwortSenden(o.id)}>
                {o.label}
              </button>
            ))
          )}

          {!istSocialMedia && frage.optionen_quelle && (
            <>
              <select value={gewaehlt} onChange={(e) => setGewaehlt(e.target.value)}>
                <option value="">Bitte wählen</option>
                {optionenListe.map((o) => (
                  <option key={o.id} value={o.id}>
                    {o.label}
                  </option>
                ))}
              </select>
              <button onClick={() => antwortSenden(gewaehlt)} disabled={!gewaehlt}>
                Senden
              </button>
            </>
          )}

          {!istSocialMedia && frage.typ === 'timestamp' && (
            <button onClick={() => antwortSenden(true)}>
              Meine Eltern sind einverstanden
            </button>
          )}

          {!istSocialMedia &&
            !frage.optionen &&
            !frage.optionen_quelle &&
            frage.typ !== 'timestamp' && (
              <>
                <input value={eingabe} onChange={(e) => setEingabe(e.target.value)} />
                <button onClick={() => antwortSenden(wertAusEingabe())}>Senden</button>
              </>
            )}

          {frage.ueberspringbar && (
            <p>
              <button onClick={() => antwortSenden(null)}>Überspringen</button>
            </p>
          )}
        </section>
      )}

      {frage && frage.fertig && (
        <section>
          <h2>Fertig!</h2>
          <Hinweise hinweise={frage.hinweise} />
          <p>Danke, deine Angaben sind gespeichert. Wir melden uns bei dir.</p>
        </section>
      )}
      {frage && frage.gesperrt && <p>Die Anmeldung ist leider nicht möglich.</p>}
      {fehler && <p>Fehler: {fehler}</p>}
    </main>
  )
}

export default App