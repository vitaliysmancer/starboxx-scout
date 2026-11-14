import { useEffect, useRef, useState } from 'react'
import './Fotos.css'

const MAX_ANZAHL = 5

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

function Fotos({ api, token }) {
  const kameraRef = useRef(null)
  const galerieRef = useRef(null)
  const urlsRef = useRef([])
  const [fotos, setFotos] = useState([])
  const [laeuft, setLaeuft] = useState(false)
  const [fehler, setFehler] = useState(null)

  useEffect(() => {
    // beim Verlassen der Seite die Vorschau-Adressen freigeben
    return () => {
      urlsRef.current.forEach((url) => URL.revokeObjectURL(url))
    }
  }, [])

  async function hochladen(dateien) {
    setFehler(null)
    setLaeuft(true)
    let anzahl = fotos.length
    try {
      for (const datei of dateien) {
        if (anzahl >= MAX_ANZAHL) {
          setFehler(`Maximal ${MAX_ANZAHL} Fotos`)
          break
        }
        const formular = new FormData()
        formular.append('datei', datei)
        const antwort = await fetch(`${api}/sessions/${token}/fotos`, {
          method: 'POST',
          body: formular,
        })
        if (!antwort.ok) {
          throw await serverFehler(antwort, 'Das Foto konnte nicht hochgeladen werden')
        }
        const ergebnis = await antwort.json()
        const url = URL.createObjectURL(datei)
        urlsRef.current.push(url)
        anzahl += 1
        setFotos((alt) => [...alt, { id: ergebnis.id, url: url }])
      }
    } catch (e) {
      setFehler(fehlerText(e))
    } finally {
      setLaeuft(false)
    }
  }

  async function entfernen(foto) {
    setFehler(null)
    setLaeuft(true)
    try {
      const antwort = await fetch(`${api}/sessions/${token}/fotos/${foto.id}`, {
        method: 'DELETE',
      })
      if (!antwort.ok) {
        throw await serverFehler(antwort, 'Das Foto konnte nicht entfernt werden')
      }
      URL.revokeObjectURL(foto.url)
      urlsRef.current = urlsRef.current.filter((u) => u !== foto.url)
      setFotos((alt) => alt.filter((f) => f.id !== foto.id))
    } catch (e) {
      setFehler(fehlerText(e))
    } finally {
      setLaeuft(false)
    }
  }

  function dateienGewaehlt(e) {
    const dateien = Array.from(e.target.files)
    e.target.value = ''
    if (dateien.length > 0) {
      hochladen(dateien)
    }
  }

  const voll = fotos.length >= MAX_ANZAHL

  return (
    <section className="fotos">
      <h3>Fotos hinzufügen (freiwillig)</h3>
      <p>
        Du kannst bis zu {MAX_ANZAHL} Fotos hinzufügen. Sie werden unverändert gespeichert,
        auch eventuell enthaltene Aufnahmedaten (zum Beispiel der Ort).
      </p>

      <div className="zeile">
        <button
          className="btn"
          onClick={() => kameraRef.current.click()}
          disabled={laeuft || voll}
        >
          Foto aufnehmen
        </button>
        <button
          className="btn btn-zweit"
          onClick={() => galerieRef.current.click()}
          disabled={laeuft || voll}
        >
          Aus Galerie wählen
        </button>
      </div>

      <input
        ref={kameraRef}
        className="verborgen"
        type="file"
        accept="image/*"
        capture="environment"
        onChange={dateienGewaehlt}
      />
      <input
        ref={galerieRef}
        className="verborgen"
        type="file"
        accept="image/*"
        multiple
        onChange={dateienGewaehlt}
      />

      <p className="klein">
        {fotos.length} von {MAX_ANZAHL} Fotos
      </p>
      {laeuft && <p className="klein">Bitte warten…</p>}

      {fotos.length > 0 && (
        <ul className="vorschau">
          {fotos.map((foto, i) => (
            <li key={foto.id}>
              <img src={foto.url} alt={`Foto ${i + 1}`} />
              <button
                type="button"
                className="foto-weg"
                aria-label={`Foto ${i + 1} entfernen`}
                onClick={() => entfernen(foto)}
                disabled={laeuft}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}

      {fehler && (
        <p className="fehler" role="alert">
          Fehler: {fehler}
        </p>
      )}
    </section>
  )
}

export default Fotos