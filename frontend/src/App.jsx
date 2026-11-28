import { useState, useEffect, useRef } from 'react'
import { flushSync } from 'react-dom'
import Diktat from './Diktat.jsx'
import Fotos from './Fotos.jsx'
import Standort from './Standort.jsx'
import { fehlerText, serverFehler } from './fehler.js'

// Adresse des Servers: beim Bauen für den Server über VITE_API_URL setzen,
// lokal bleibt es bei der Entwicklungsadresse
const API = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'
const PLATTFORMEN = ['Instagram', 'TikTok', 'YouTube', 'LinkedIn', 'Facebook']
// pro Nachricht gehen zwei KI-Anfragen raus (lesen, antworten): etwas mehr Zeit
const KI_TIMEOUT_MS = 40000
// Token der Sitzung im Browser: nach Neuladen oder Verbindungsabbruch geht das Gespräch weiter
const TOKEN_SCHLUESSEL = 'scout_token'

function tokenMerken(token) {
  try {
    localStorage.setItem(TOKEN_SCHLUESSEL, token)
  } catch {
    // Speicher gesperrt (zum Beispiel privater Modus): dann läuft es ohne Fortsetzen
  }
}

function tokenVergessen() {
  try {
    localStorage.removeItem(TOKEN_SCHLUESSEL)
  } catch {
    // nichts zu tun
  }
}

function tokenLesen() {
  try {
    return localStorage.getItem(TOKEN_SCHLUESSEL)
  } catch {
    return null
  }
}

const HINWEIS_TEXTE = {
  bmi_pruefen:
    'Deine Angaben zu Größe und Gewicht wirken ungewöhnlich. Bitte prüfe sie noch einmal.',
}

// Fragen mit eigener Steuerung (Schaltflächen, Listen); alle anderen beantwortet man im Eingabefeld
function frageHatSteuerung(frage) {
  return (
    frage.field_id === 'social_media' ||
    frage.typ === 'timestamp' ||
    Boolean(frage.optionen) ||
    Boolean(frage.optionen_quelle)
  )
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

function Sedcard({ eintraege, fortschritt }) {
  // zugeklappt nur eine schmale Zeile mit Prozentzahl, aufgeklappt die Liste über dem Gespräch
  const [offen, setOffen] = useState(false)
  return (
    <div className="sedcard">
      <button
        type="button"
        className="sedcard-kopf"
        aria-expanded={offen}
        onClick={() => setOffen(!offen)}
      >
        <span>Deine Sedcard</span>
        <span className="sedcard-prozent">{fortschritt} %</span>
        <span className="sedcard-pfeil" aria-hidden="true">
          {offen ? '▲' : '▼'}
        </span>
      </button>
      <div
        className="fortschritt"
        role="progressbar"
        aria-label="Fortschritt"
        aria-valuenow={fortschritt}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div className="fortschritt-balken" style={{ width: fortschritt + '%' }} />
      </div>
      {offen && (
        <div className="sedcard-panel">
          <div className="leiste-innen">
            {eintraege.length === 0 ? (
              <p className="klein">Noch keine Angaben.</p>
            ) : (
              <dl className="sed-liste">
                {eintraege.map((e) => (
                  <div key={e.field_id} className="sed-zeile">
                    <dt>{e.label}</dt>
                    <dd>{e.werte.join(', ')}</dd>
                  </div>
                ))}
              </dl>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

function FrageEingabe({ frage, api, beschaeftigt, onAntwort, onFehler, vorgabe }) {
  const [auswahl, setAuswahl] = useState([])
  // vorgabe: schon bekannte Auswahl, zum Beispiel das Land aus dem Standort
  const [gewaehlt, setGewaehlt] = useState(vorgabe || '')
  const [optionenListe, setOptionenListe] = useState([])
  const [plattform, setPlattform] = useState(PLATTFORMEN[0])
  const [profilname, setProfilname] = useState('')
  const [konten, setKonten] = useState([])

  useEffect(() => {
    if (!frage.optionen_quelle) {
      return undefined
    }
    let aktuell = true
    async function laden() {
      try {
        const antwort = await fetch(`${api}/optionen/${frage.optionen_quelle}`)
        if (!antwort.ok) {
          throw new Error('Status ' + antwort.status)
        }
        const daten = await antwort.json()
        if (aktuell) {
          setOptionenListe(daten.optionen)
        }
      } catch (e) {
        if (aktuell) {
          onFehler(fehlerText(e))
        }
      }
    }
    laden()
    return () => {
      aktuell = false
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [frage.optionen_quelle, api])

  const istSocialMedia = frage.field_id === 'social_media'
  const mehrfach = !istSocialMedia && frage.typ === 'multi_choice' && Boolean(frage.optionen)
  const einzeln = !istSocialMedia && !mehrfach && Boolean(frage.optionen)
  const liste = !istSocialMedia && Boolean(frage.optionen_quelle)
  const zustimmung = !istSocialMedia && frage.typ === 'timestamp'
  const hatSteuerung = frageHatSteuerung(frage)

  if (!hatSteuerung && !frage.ueberspringbar) {
    return null
  }

  function auswahlUmschalten(id) {
    setAuswahl(auswahl.includes(id) ? auswahl.filter((x) => x !== id) : [...auswahl, id])
  }

  function kontoHinzufuegen() {
    const name = profilname.trim()
    if (!name) {
      return
    }
    setKonten([...konten, { plattform: plattform, profilname: name }])
    setProfilname('')
  }

  function labelZu(id) {
    const treffer = (frage.optionen || []).find((o) => o.id === id)
    return treffer ? treffer.label : id
  }

  return (
    <div className="frage-block">
      {hatSteuerung && (
        <p className="frage-label">
          {frage.label}
          {mehrfach && <span className="klein"> (Mehrfachauswahl möglich)</span>}
        </p>
      )}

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
            disabled={beschaeftigt || konten.length === 0}
            onClick={() =>
              onAntwort(
                frage,
                konten,
                konten.map((k) => `${k.plattform}: ${k.profilname}`).join(', '),
              )
            }
          >
            Senden
          </button>
        </>
      )}

      {mehrfach && (
        <>
          <div className="chips">
            {frage.optionen.map((o) => (
              <button
                key={o.id}
                className={'chip' + (auswahl.includes(o.id) ? ' aktiv' : '')}
                aria-pressed={auswahl.includes(o.id)}
                disabled={beschaeftigt}
                onClick={() => auswahlUmschalten(o.id)}
              >
                {o.label}
              </button>
            ))}
          </div>
          <button
            className="btn"
            disabled={beschaeftigt || auswahl.length === 0}
            onClick={() => onAntwort(frage, auswahl, auswahl.map(labelZu).join(', '))}
          >
            Senden
          </button>
        </>
      )}

      {einzeln && (
        <div className="chips">
          {frage.optionen.map((o) => (
            <button
              key={o.id}
              className="chip"
              disabled={beschaeftigt}
              onClick={() => onAntwort(frage, o.id, o.label)}
            >
              {o.label}
            </button>
          ))}
        </div>
      )}

      {liste && (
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
            disabled={beschaeftigt || !gewaehlt}
            onClick={() =>
              onAntwort(
                frage,
                gewaehlt,
                (optionenListe.find((o) => o.id === gewaehlt) || { label: gewaehlt }).label,
              )
            }
          >
            Senden
          </button>
        </div>
      )}

      {zustimmung && (
        <button
          className="btn"
          disabled={beschaeftigt}
          onClick={() => onAntwort(frage, true, 'Meine Eltern sind einverstanden')}
        >
          Meine Eltern sind einverstanden
        </button>
      )}

      {frage.ueberspringbar && (
        <div className="aktionen">
          <button
            className="btn btn-link"
            disabled={beschaeftigt}
            onClick={() => onAntwort(frage, null, 'Überspringen')}
          >
            {hatSteuerung ? 'Überspringen' : `${frage.label} überspringen`}
          </button>
        </div>
      )}
    </div>
  )
}

function App() {
  const [token, setToken] = useState(null)
  const [einwilligung, setEinwilligung] = useState(false)
  const [nachrichten, setNachrichten] = useState([])
  const [fragen, setFragen] = useState([])
  const [sedcard, setSedcard] = useState([])
  const [fortschritt, setFortschritt] = useState(0)
  const [fertig, setFertig] = useState(false)
  // beendet: die Person hat auf „Beenden“ getippt; bis dahin läuft das Gespräch weiter (Vertiefung)
  const [beendet, setBeendet] = useState(false)
  const [gesperrt, setGesperrt] = useState(false)
  const [hinweise, setHinweise] = useState([])
  const [eingabe, setEingabe] = useState('')
  const [meldung, setMeldung] = useState(null)
  const [beschaeftigt, setBeschaeftigt] = useState(false)
  const [fehler, setFehler] = useState(null)
  // Eingabefeld bei Fragen mit Schaltflächen nur auf Wunsch zeigen
  const [schreiben, setSchreiben] = useState(false)
  // Land aus dem Standort: wird bei der Frage nach dem Land vorausgewählt
  const [landVorgabe, setLandVorgabe] = useState('')
  // true, solange eine gespeicherte Sitzung geladen wird
  const [laedt, setLaedt] = useState(() => Boolean(tokenLesen()))
  // Hinweise, die schon einmal angezeigt wurden
  const gesehenRef = useRef([])
  const endeRef = useRef(null)

  const letzteRef = useRef(null)
  const eingabeRef = useRef(null)

  // neue Antwort des Scouts: Anfang der Nachricht zeigen, damit nichts überlesen wird;
  // eigene Nachricht und Wartepunkte: ans Ende
  useEffect(() => {
    const letzte = nachrichten[nachrichten.length - 1]
    if (letzte && letzte.rolle === 'assistant' && letzteRef.current) {
      letzteRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' })
    } else if (endeRef.current) {
      endeRef.current.scrollIntoView({ behavior: 'smooth', block: 'end' })
    }
  }, [nachrichten])

  useEffect(() => {
    if (beschaeftigt && endeRef.current) {
      endeRef.current.scrollIntoView({ behavior: 'smooth', block: 'end' })
    }
  }, [beschaeftigt])

  // gespeicherte Sitzung beim Start wieder aufnehmen
  useEffect(() => {
    const gespeichert = tokenLesen()
    if (!gespeichert) {
      return
    }
    async function fortsetzen() {
      try {
        const antwort = await fetch(`${API}/sessions/${gespeichert}/status`)
        if (antwort.status === 404) {
          tokenVergessen()
          return
        }
        if (!antwort.ok) {
          throw new Error('Status ' + antwort.status)
        }
        const daten = await antwort.json()
        setToken(gespeichert)
        setEinwilligung(Boolean(daten.einwilligung) || Boolean(daten.gesperrt))
        if (daten.einwilligung) {
          const verlauf = await fetch(`${API}/sessions/${gespeichert}/messages`)
          if (verlauf.ok) {
            setNachrichten((await verlauf.json()).nachrichten)
          }
          zustandUebernehmen(daten)
        }
      } catch (e) {
        setFehler(fehlerText(e))
      } finally {
        setLaedt(false)
      }
    }
    fortsetzen()
  }, [])

  async function anfragen(pfad, optionen) {
    const antwort = await fetch(`${API}/sessions/${token}${pfad}`, optionen)
    if (!antwort.ok) {
      throw await serverFehler(antwort, 'Das hat leider nicht geklappt')
    }
    return antwort.json()
  }

  function zustandUebernehmen(daten) {
    if (daten.gesperrt) {
      setGesperrt(true)
      setFragen([])
      return
    }
    if (daten.antwort) {
      setNachrichten((alt) => [...alt, { rolle: 'assistant', inhalt: daten.antwort }])
    }
    setFragen(daten.fragen || [])
    setSedcard(daten.sedcard || [])
    setFortschritt(daten.fortschritt || 0)
    setFertig(Boolean(daten.fertig))
    setBeendet(Boolean(daten.beendet))
    // jeder Hinweis wird nur einmal angezeigt
    const neu = (daten.hinweise || []).filter((h) => !gesehenRef.current.includes(h))
    gesehenRef.current = [...gesehenRef.current, ...neu]
    setHinweise(neu)
  }

  async function statusLaden() {
    zustandUebernehmen(await anfragen('/status'))
  }

  async function nachrichtAnfragen(inhalt, modus) {
    const abbruch = new AbortController()
    const timer = setTimeout(() => abbruch.abort(), KI_TIMEOUT_MS)
    try {
      const daten = await anfragen('/messages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ inhalt: inhalt, modus: modus }),
        signal: abbruch.signal,
      })
      zustandUebernehmen(daten)
    } finally {
      clearTimeout(timer)
    }
  }

  async function sessionStarten() {
    try {
      const antwort = await fetch(`${API}/sessions`, { method: 'POST' })
      if (!antwort.ok) {
        throw new Error('Status ' + antwort.status)
      }
      const daten = await antwort.json()
      tokenMerken(daten.session_token)
      setToken(daten.session_token)
      setEinwilligung(false)
      setNachrichten([])
      setFragen([])
      setSedcard([])
      setFortschritt(0)
      setFertig(false)
      setBeendet(false)
      setGesperrt(false)
      setHinweise([])
      setEingabe('')
      setMeldung(null)
      setSchreiben(false)
      setLandVorgabe('')
      gesehenRef.current = []
      setFehler(null)
    } catch (e) {
      setFehler(fehlerText(e))
    }
  }

  async function einwilligungSenden() {
    setBeschaeftigt(true)
    try {
      const antwort = await fetch(`${API}/sessions/${token}/einwilligung`, { method: 'POST' })
      if (!antwort.ok) {
        throw new Error('Status ' + antwort.status)
      }
      setEinwilligung(true)
      setFehler(null)
      await nachrichtAnfragen('Hallo', 'anfang')
    } catch (e) {
      setFehler(fehlerText(e))
    } finally {
      setBeschaeftigt(false)
    }
  }

  async function textSenden() {
    const text = eingabe.trim()
    if (!text || beschaeftigt) {
      return
    }
    setBeschaeftigt(true)
    setEingabe('')
    setSchreiben(false)
    setMeldung(null)
    setFehler(null)
    setNachrichten((alt) => [...alt, { rolle: 'user', inhalt: text }])
    try {
      await nachrichtAnfragen(text, 'text')
    } catch (e) {
      // die Nachricht kam nicht an: zurück ins Feld, damit nichts verloren geht
      setNachrichten((alt) => alt.slice(0, -1))
      setEingabe(text)
      setSchreiben(true)
      setFehler(fehlerText(e))
      try {
        await statusLaden()
      } catch {
        // Stand bleibt wie er war
      }
    } finally {
      setBeschaeftigt(false)
    }
  }

  async function antwortSenden(frage, wert, anzeige) {
    // Schaltfläche: erst speichern, dann kommentiert die KI (ohne erneut zu lesen)
    if (beschaeftigt) {
      return
    }
    setBeschaeftigt(true)
    setFehler(null)
    try {
      const antwort = await fetch(`${API}/sessions/${token}/antworten`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ field_id: frage.field_id, wert: wert }),
      })
      if (!antwort.ok) {
        throw await serverFehler(antwort, 'Ungültige Eingabe')
      }
      const daten = await antwort.json()
      if (daten.gesperrt) {
        zustandUebernehmen(daten)
        return
      }
      setNachrichten((alt) => [...alt, { rolle: 'user', inhalt: anzeige }])
      try {
        await nachrichtAnfragen(anzeige, 'auswahl')
      } catch (e) {
        // die Antwort ist gespeichert, nur die KI-Antwort fehlt
        setFehler(fehlerText(e))
        await statusLaden()
      }
    } catch (e) {
      setFehler(fehlerText(e))
    } finally {
      setBeschaeftigt(false)
    }
  }

  async function gespraechBeenden() {
    if (beschaeftigt) {
      return
    }
    setBeschaeftigt(true)
    setFehler(null)
    try {
      await anfragen('/beenden', { method: 'POST' })
      setBeendet(true)
      setFragen([])
    } catch (e) {
      setFehler(fehlerText(e))
    } finally {
      setBeschaeftigt(false)
    }
  }

  function textAnfuegen(text) {
    // diktierter Text wird an die Eingabe angehängt, gesendet wird erst per Knopf
    setEingabe((alt) => (alt ? alt + ' ' : '') + text)
  }

  function meldungSetzen(text, istFehler) {
    setMeldung(text ? { text: text, fehler: Boolean(istFehler) } : null)
  }

  function schreibenOeffnen() {
    // synchron rendern, damit die Tastatur beim Tippen auf dem Handy aufgeht
    flushSync(() => setSchreiben(true))
    if (eingabeRef.current) {
      eingabeRef.current.focus()
    }
  }

  function adresseUebernehmen(text, vorschlag) {
    setEingabe(text)
    setSchreiben(true)
    setLandVorgabe((vorschlag && vorschlag.land_id) || '')
  }

  const imGespraech = token && einwilligung && !gesperrt
  const leisteSichtbar = imGespraech && !beendet
  // Vertiefung: alle Fragen beantwortet, das Gespräch läuft weiter bis „Beenden“
  const vertiefung = fertig && !beendet
  // Freitext-Fragen brauchen das Eingabefeld, bei Fragen mit Schaltflächen reicht ein kleiner Knopf
  const eingabeSichtbar = schreiben || fragen.length === 0 || fragen.some((f) => !frageHatSteuerung(f))

  return (
    <div className="app">
      <header className="kopf">
        <span className="marke">Starboxx</span>
        <span className="produkt">Scout</span>
      </header>

      {imGespraech && <Sedcard eintraege={sedcard} fortschritt={fortschritt} />}

      <main className="seite">
        <section className="karte">
          {laedt && <p>Einen Moment, dein Gespräch wird geladen …</p>}

          {!token && !laedt && (
            <>
              <h1>Willkommen bei Starboxx Scout</h1>
              <p>
                Melde dich in wenigen Minuten für die Kartei an. Wir unterhalten uns kurz, du
                kannst schreiben, diktieren oder die Auswahlfelder antippen.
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
              <p>
                Deine Nachrichten im Gespräch, auch Name und Wohnort, werden zur Auswertung an
                den KI-Dienst Google Gemini gesendet. Wenn du einen Adressvorschlag über deinen
                Standort nutzt, gehen die Koordinaten kurz an den Kartendienst Nominatim
                (OpenStreetMap) und werden nicht gespeichert.
              </p>
              <button className="btn" onClick={einwilligungSenden} disabled={beschaeftigt}>
                Ich stimme zu
              </button>
            </>
          )}

          {imGespraech && (
            <div className="chat" aria-live="polite">
              {nachrichten.map((n, i) => (
                <div
                  key={i}
                  ref={i === nachrichten.length - 1 ? letzteRef : null}
                  className={'blase ' + (n.rolle === 'user' ? 'blase-user' : 'blase-ki')}
                >
                  {n.inhalt}
                </div>
              ))}
              {beschaeftigt && (
                <div className="blase blase-ki blase-tippt" role="status">
                  …
                </div>
              )}
            </div>
          )}

          {imGespraech && !fertig && fragen.length > 0 && (
            <div className="fragen">
              {fragen.map((f) => (
                <FrageEingabe
                  key={f.field_id}
                  frage={f}
                  api={API}
                  beschaeftigt={beschaeftigt}
                  onAntwort={antwortSenden}
                  onFehler={setFehler}
                  vorgabe={f.field_id === 'land' ? landVorgabe : ''}
                />
              ))}
              {/* Standort-Knopf beim Wohnort und bei der Straße */}
              {fragen.some((f) => f.field_id === 'wohnort' || f.field_id === 'strasse_hausnummer') && (
                <Standort api={API} token={token} onAdresse={adresseUebernehmen} />
              )}
            </div>
          )}

          {imGespraech && <Hinweise hinweise={hinweise} />}

          {imGespraech && beendet && (
            <div className="erfolg">
              <h2>Fertig!</h2>
              <p>Danke, deine Angaben sind gespeichert. Wir melden uns bei dir.</p>
              <Fotos api={API} token={token} />
            </div>
          )}

          {token && einwilligung && gesperrt && (
            <p className="hinweis">Die Anmeldung ist leider nicht möglich.</p>
          )}

          {fehler && !leisteSichtbar && (
            <p className="fehler" role="alert">
              Fehler: {fehler}
            </p>
          )}

          {import.meta.env.DEV && token && <p className="klein">Token: {token}</p>}
          <div ref={endeRef} />
        </section>
      </main>

      {leisteSichtbar && (
        <div className="eingabeleiste">
          <div className="leiste-innen">
            {fehler && (
              <p className="fehler" role="alert">
                Fehler: {fehler}
              </p>
            )}
            {meldung && (
              <p className={meldung.fehler ? 'fehler' : 'klein'} role="status">
                {meldung.text}
              </p>
            )}
            {vertiefung && (
              <button
                type="button"
                className="btn btn-link"
                onClick={gespraechBeenden}
                disabled={beschaeftigt}
              >
                Beenden
              </button>
            )}
            {eingabeSichtbar ? (
              <div className="eingabe-zeile">
                <input
                  ref={eingabeRef}
                  className="feld"
                  aria-label="Deine Nachricht"
                  placeholder="Deine Antwort …"
                  value={eingabe}
                  disabled={beschaeftigt}
                  onChange={(e) => setEingabe(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      textSenden()
                    }
                  }}
                />
                <Diktat key="diktat" onText={textAnfuegen} onMeldung={meldungSetzen} />
                <button className="btn" onClick={textSenden} disabled={beschaeftigt || !eingabe.trim()}>
                  Senden
                </button>
              </div>
            ) : (
              <button type="button" className="schreiben-knopf" onClick={schreibenOeffnen}>
                Lieber schreiben oder diktieren
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default App