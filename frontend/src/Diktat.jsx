import { useEffect, useRef, useState } from 'react'
import './Diktat.css'

const SPRACHE = 'de-DE'
const Erkennung =
  typeof window !== 'undefined' ? window.SpeechRecognition || window.webkitSpeechRecognition : undefined

// Nur anbieten, wenn die Erkennung auf dem Gerät laufen kann (kein Umweg über einen Server)
function lokalUnterstuetzt() {
  return (
    Boolean(Erkennung) &&
    'processLocally' in Erkennung.prototype &&
    typeof Erkennung.available === 'function' &&
    typeof Erkennung.install === 'function'
  )
}

function fehlerFuerCode(code) {
  if (code === 'not-allowed' || code === 'service-not-allowed') {
    return 'Der Zugriff auf das Mikrofon wurde nicht erlaubt.'
  }
  if (code === 'no-speech') {
    return 'Es wurde nichts gehört. Prüfe, ob das richtige Mikrofon eingestellt ist.'
  }
  if (code === 'audio-capture') {
    return 'Es wurde kein Mikrofon gefunden.'
  }
  if (code === 'language-not-supported') {
    return 'Deutsch wird auf diesem Gerät nicht unterstützt.'
  }
  return 'Die Spracheingabe hat nicht funktioniert.'
}

function Diktat({ onText, onMeldung }) {
  const erkennungRef = useRef(null)
  const [status, setStatus] = useState('bereit')

  useEffect(() => {
    // beim Verlassen der Frage die Aufnahme abbrechen und die Handler lösen,
    // damit kein verspäteter Text in die nächste Frage gelangt
    return () => {
      const erkennung = erkennungRef.current
      if (erkennung) {
        erkennung.onresult = null
        erkennung.onerror = null
        erkennung.onend = null
        erkennung.abort()
      }
    }
  }, [])

  async function starten() {
    onMeldung(null)
    try {
      setStatus('laedt')
      onMeldung('Sprachpaket wird geprüft…', false)
      const optionen = { langs: [SPRACHE], processLocally: true }
      const verfuegbar = await Erkennung.available(optionen)
      if (verfuegbar === 'unavailable') {
        throw new Error('Die Spracheingabe auf dem Gerät ist für Deutsch nicht verfügbar.')
      }
      if (verfuegbar !== 'available') {
        const installiert = await Erkennung.install(optionen)
        if (!installiert) {
          throw new Error('Das Sprachpaket konnte nicht geladen werden.')
        }
      }

      // Der Browser meldet während einer Aufnahme mehrfach das bisherige Gesamtergebnis.
      // Deshalb nur die letzte vollständige Fassung merken und am Ende einmal übergeben.
      let gesamtText = ''
      let fehlerAufgetreten = false

      const erkennung = new Erkennung()
      erkennung.lang = SPRACHE
      erkennung.processLocally = true
      erkennung.continuous = false
      erkennung.interimResults = false
      erkennung.onresult = (ereignis) => {
        gesamtText = Array.from(ereignis.results)
          .map((ergebnis) => ergebnis[0].transcript)
          .join(' ')
          .trim()
      }
      erkennung.onerror = (ereignis) => {
        fehlerAufgetreten = true
        onMeldung(fehlerFuerCode(ereignis.error), true)
      }
      erkennung.onend = () => {
        erkennungRef.current = null
        setStatus('bereit')
        if (fehlerAufgetreten) {
          return // die Fehlermeldung bleibt stehen
        }
        if (gesamtText) {
          onText(gesamtText)
          onMeldung(null)
        } else {
          onMeldung('Es wurde nichts erkannt. Bitte versuche es noch einmal.', true)
        }
      }
      erkennungRef.current = erkennung
      erkennung.start()
      setStatus('hoert')
      onMeldung('Ich höre zu… (die Erkennung läuft auf deinem Gerät)', false)
    } catch (e) {
      onMeldung(e.message, true)
      setStatus('bereit')
    }
  }

  function beenden() {
    if (erkennungRef.current) {
      erkennungRef.current.stop()
    }
  }

  if (!lokalUnterstuetzt()) {
    return null
  }

  const hoert = status === 'hoert'
  return (
    <button
      type="button"
      className={'btn btn-zweit mikro' + (hoert ? ' aktiv' : '')}
      aria-label={hoert ? 'Diktieren beenden' : 'Diktieren'}
      aria-pressed={hoert}
      onClick={hoert ? beenden : starten}
      disabled={status === 'laedt'}
    >
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.3-3c0 3-2.54 5.1-5.3 5.1S6.7 14 6.7 11H5c0 3.41 2.72 6.23 6 6.72V21h2v-3.28c3.28-.48 6-3.3 6-6.72h-1.7z" />
      </svg>
    </button>
  )
}

export default Diktat