import { useState, useEffect, useRef } from 'react'
import Diktat from './Diktat.jsx'
import Fotos from './Fotos.jsx'
import Standort from './Standort.jsx'
import { fehlerText, serverFehler } from './fehler.js'

// Adresse des Servers: beim Bauen für den Server über VITE_API_URL setzen,
// lokal bleibt es bei der Entwicklungsadresse
const API = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'
const PLATTFORMEN = ['Instagram', 'TikTok', 'YouTube', 'LinkedIn', 'Facebook']
// so lange wartet die Oberfläche auf die KI, danach bleibt der Text aus dem Schema
const KI_TIMEOUT_MS = 15000
const HINWEIS_TEXTE = {
  bmi_pruefen:
    'Deine Angaben zu Größe und Gewicht wirken ungewöhnlich. Bitte prüfe sie noch einmal.',
}

function Hinweise({ hinweise }) {
  const texte = (hinweise || []).map((h) => HINWEIS_TEXTE[h]).filter(Boolean)
  if (texte.length === 0) {
    return null
  }
  return (
    <>
      {texte.map((t) => (
        <p key={t} className="hinweis">
          {t}
        </p>
      ))}
    </>
  )
}

function App() {
  const [token, setToken] = useState(null)
  const [einwilligung, setEinwilligung] = useState(false)
  const [frage, setFrage] = useState(null)
  const [hinweise, setHinweise] = useState([])
  const [eingabe, setEingabe] = useState('')
  const [meldung, setMeldung] = useState(null)
  const [auswahl, setAuswahl] = useState([])
  const [optionenListe, setOptionenListe] = useState([])
  const [gewaehlt, setGewaehlt] = useState('')
  const [plattform, setPlattform] = useState(PLATTFORMEN[0])
  const [profilname, setProfilname] = useState('')
  const [konten, setKonten] = useState([])
  const [fehler, setFehler] = useState(null)
  // von der KI formulierte Frage: { feldId, text }
  const [ki, setKi] = useState(null)
  // Hinweise, die schon einmal angezeigt wurden (kein erneutes Rendern nötig)
  const gesehenRef = useRef([])
  // aktuelle Frage und ob die KI schon begrüßt hat (ohne erneutes Rendern)
  const feldRef = useRef(null)
  const kiGestartetRef = useRef(false)
  // aktuelle Sitzung und Warteschlange: die KI-Anfragen laufen nacheinander
  const sitzungRef = useRef(null)
  const kiKetteRef = useRef(Promise.resolve())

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

  function kiFormulieren(sessionToken, feldId, nachricht) {
    // Anfragen stehen in einer Reihe, damit sich "Hallo" und "Weiter" nicht überholen
    kiKetteRef.current = kiKetteRef.current.then(() =>
      kiAnfrage(sessionToken, feldId, nachricht),
    )
  }

  async function kiAnfrage(sessionToken, feldId, nachricht) {
    // Die KI formuliert nur die Frage. Gesendet wird nie eine Antwort der Person,
    // sondern nur "Hallo" bzw. "Weiter". Bei jedem Fehler bleibt der Text aus dem Schema.
    // War die Person schon weitergegangen, wird die Anfrage gar nicht mehr gesendet.
    if (feldRef.current !== feldId || sitzungRef.current !== sessionToken) {
      return
    }
    const abbruch = new AbortController()
    const timer = setTimeout(() => abbruch.abort(), KI_TIMEOUT_MS)
    try {
      const antwort = await fetch(`${API}/sessions/${sessionToken}/messages`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ inhalt: nachricht }),
        signal: abbruch.signal,
      })
      if (!antwort.ok) {
        return
      }
      const daten = await antwort.json()
      const text = (daten.antwort || '').trim()
      // nur anzeigen, wenn die Person noch bei derselben Frage ist
      if (text && feldRef.current === feldId && sitzungRef.current === sessionToken) {
        setKi({ feldId: feldId, text: text })
      }
    } catch {
      // KI nicht erreichbar oder zu langsam: der Schema-Text bleibt stehen
    } finally {
      clearTimeout(timer)
    }
  }

  async function frageLaden(sessionToken) {
    const antwort = await fetch(`${API}/sessions/${sessionToken}/fortsetzen`)
    if (!antwort.ok) {
      throw new Error('Status ' + antwort.status)
    }
    const daten = await antwort.json()
    // jeder Hinweis wird nur einmal angezeigt: bei der ersten Frage, die ihn mitbringt
    const neu = (daten.hinweise || []).filter((h) => !gesehenRef.current.includes(h))
    gesehenRef.current = [...gesehenRef.current, ...neu]
    setHinweise(neu)
    setFrage(daten)

    // bei einer neuen Frage die KI um eine freundliche Formulierung bitten (ohne zu warten)
    const neueFrage = daten.field_id && daten.field_id !== feldRef.current
    feldRef.current = daten.field_id ?? null
    if (neueFrage && !daten.fertig && !daten.gesperrt) {
      const nachricht = kiGestartetRef.current ? 'Weiter' : 'Hallo'
      kiGestartetRef.current = true
      kiFormulieren(sessionToken, daten.field_id, nachricht)
    }
  }

  async function sessionStarten() {
    try {
      const antwort = await fetch(`${API}/sessions`, { method: 'POST' })
      if (!antwort.ok) {
        throw new Error('Status ' + antwort.status)
      }
      const daten = await antwort.json()
      setToken(daten.session_token)
      sitzungRef.current = daten.session_token
      kiKetteRef.current = Promise.resolve()
      setEinwilligung(false)
      setFrage(null)
      setHinweise([])
      setMeldung(null)
      setKi(null)
      gesehenRef.current = []
      feldRef.current = null
      kiGestartetRef.current = false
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
        throw await serverFehler(antwort, 'Ungültige Eingabe')
      }
      setEingabe('')
      setMeldung(null)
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

  function textAnfuegen(text) {
    // diktierter Text wird an die Eingabe angehängt, gesendet wird erst per Knopf
    setEingabe((alt) => (alt ? alt + ' ' : '') + text)
  }

  function adresseUebernehmen(text) {
    // der Adressvorschlag ersetzt die Eingabe, bestätigt wird erst per Knopf
    setEingabe(text)
  }

  function meldungSetzen(text, istFehler) {
    setMeldung(text ? { text: text, fehler: Boolean(istFehler) } : null)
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
  // Text der KI, solange er zur aktuellen Frage passt, sonst der Text aus dem Schema
  const kiAktiv = Boolean(frage && ki && ki.feldId === frage.field_id)
  const frageText = kiAktiv ? ki.text : frage ? frage.label : ''

  return (
    <>
      <header className="kopf">
        <span className="marke">Starboxx</span>
        <span className="produkt">Scout</span>
      </header>

      <main className="seite">
        <section className="karte">
          {!token && (
            <>
              <h1>Willkommen bei Starboxx Scout</h1>
              <p>
                Melde dich in wenigen Minuten für die Kartei an. Wir fragen dich Schritt
                für Schritt.
              </p>
              <button className="btn" onClick={sessionStarten}>
                Start
              </button>
            </>
          )}

          {token && !einwilligung && (
            <>
              <h2>Datenschutz</h2>
              <p>
                Für deine Anmeldung bei Starboxx speichern wir die Angaben, die du in diesem
                Gespräch machst. Du kannst jede Frage beantworten oder, wenn sie freiwillig
                ist, überspringen.
              </p>
              <button className="btn" onClick={einwilligungSenden}>
                Ich stimme zu
              </button>
            </>
          )}

          {frage && !frage.fertig && !frage.gesperrt && (
            <>
              <Hinweise hinweise={hinweise} />
              {kiAktiv && <p className="klein">{frage.label}</p>}
              <h2 className="frage">{frageText}</h2>

              {istSocialMedia && (
                <>
                  <div className="zeile">
                    <select
                      className="feld"
                      aria-label="Plattform"
                      value={plattform}
                      onChange={(e) => setPlattform(e.target.value)}
                    >
                      {PLATTFORMEN.map((p) => (
                        <option key={p} value={p}>
                          {p}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="zeile">
                    <input
                      className="feld"
                      aria-label="Profilname"
                      value={profilname}
                      onChange={(e) => setProfilname(e.target.value)}
                      placeholder="Profilname"
                    />
                    <button className="btn btn-zweit" onClick={kontoHinzufuegen}>
                      Hinzufügen
                    </button>
                  </div>
                  <ul className="konten">
                    {konten.map((k, i) => (
                      <li key={i}>
                        {k.plattform}: {k.profilname}
                      </li>
                    ))}
                  </ul>
                  <button
                    className="btn"
                    onClick={() => antwortSenden(konten)}
                    disabled={konten.length === 0}
                  >
                    Senden
                  </button>
                </>
              )}

              {!istSocialMedia && frage.typ === 'multi_choice' && frage.optionen && (
                <>
                  <div className="chips">
                    {frage.optionen.map((o) => (
                      <button
                        key={o.id}
                        className={'chip' + (auswahl.includes(o.id) ? ' aktiv' : '')}
                        aria-pressed={auswahl.includes(o.id)}
                        onClick={() => auswahlUmschalten(o.id)}
                      >
                        {o.label}
                      </button>
                    ))}
                  </div>
                  <button className="btn" onClick={() => antwortSenden(auswahl)}>
                    Senden
                  </button>
                </>
              )}

              {!istSocialMedia && frage.typ !== 'multi_choice' && frage.optionen && (
                <div className="chips">
                  {frage.optionen.map((o) => (
                    <button key={o.id} className="chip" onClick={() => antwortSenden(o.id)}>
                      {o.label}
                    </button>
                  ))}
                </div>
              )}

              {!istSocialMedia && frage.optionen_quelle && (
                <div className="zeile">
                  <select
                    className="feld"
                    aria-label={frage.label}
                    value={gewaehlt}
                    onChange={(e) => setGewaehlt(e.target.value)}
                  >
                    <option value="">Bitte wählen</option>
                    {optionenListe.map((o) => (
                      <option key={o.id} value={o.id}>
                        {o.label}
                      </option>
                    ))}
                  </select>
                  <button
                    className="btn"
                    onClick={() => antwortSenden(gewaehlt)}
                    disabled={!gewaehlt}
                  >
                    Senden
                  </button>
                </div>
              )}

              {!istSocialMedia && frage.typ === 'timestamp' && (
                <button className="btn" onClick={() => antwortSenden(true)}>
                  Meine Eltern sind einverstanden
                </button>
              )}

              {!istSocialMedia &&
                !frage.optionen &&
                !frage.optionen_quelle &&
                frage.typ !== 'timestamp' && (
                  <>
                    <div className="zeile">
                      <input
                        className="feld"
                        aria-label={frage.label}
                        value={eingabe}
                        onChange={(e) => setEingabe(e.target.value)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter') {
                            antwortSenden(wertAusEingabe())
                          }
                        }}
                      />
                      <Diktat
                        key={frage.field_id}
                        onText={textAnfuegen}
                        onMeldung={meldungSetzen}
                      />
                      <button className="btn" onClick={() => antwortSenden(wertAusEingabe())}>
                        Senden
                      </button>
                    </div>
                    {meldung && (
                      <p className={meldung.fehler ? 'fehler' : 'klein'} role="status">
                        {meldung.text}
                      </p>
                    )}
                    {frage.field_id === 'strasse_hausnummer' && (
                      <Standort api={API} token={token} onAdresse={adresseUebernehmen} />
                    )}
                  </>
                )}

              {frage.ueberspringbar && (
                <div className="aktionen">
                  <button className="btn btn-link" onClick={() => antwortSenden(null)}>
                    Überspringen
                  </button>
                </div>
              )}
            </>
          )}

          {frage && frage.fertig && (
            <div className="erfolg">
              <h2>Fertig!</h2>
              <Hinweise hinweise={hinweise} />
              <p>Danke, deine Angaben sind gespeichert. Wir melden uns bei dir.</p>
              <Fotos api={API} token={token} />
            </div>
          )}

          {frage && frage.gesperrt && (
            <p className="hinweis">Die Anmeldung ist leider nicht möglich.</p>
          )}

          {fehler && (
            <p className="fehler" role="alert">
              Fehler: {fehler}
            </p>
          )}

          {import.meta.env.DEV && token && <p className="klein">Token: {token}</p>}
        </section>
      </main>
    </>
  )
}

export default App