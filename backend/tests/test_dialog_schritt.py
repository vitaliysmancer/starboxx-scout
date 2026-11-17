import json
from datetime import date

from app.dialog_schritt import schritt_ausfuehren, status_bauen
from app.llm import MockLLM

HEUTE = date(2026, 11, 17)
GEWICHT = {"field_id": "gewicht", "label_de": "Gewicht (kg)", "type": "integer", "required": True, "min": 5, "max": 300}
GROESSE = {"field_id": "koerpergroesse", "label_de": "Körpergröße (cm)", "type": "integer", "required": True, "min": 30, "max": 250}
EMAIL = {"field_id": "email", "label_de": "E-Mail-Adresse", "type": "email", "required": True}
BERUF = {"field_id": "beruf", "label_de": "Beruf", "type": "text", "required": False}
FELDER = [GEWICHT, GROESSE, EMAIL, BERUF]


class Speicher:
    def __init__(self, antworten=None):
        self.gespeichert = {}
        self.antworten = antworten or {}

    def __call__(self, feld_id, wert):
        if feld_id in self.antworten:
            return self.antworten[feld_id]
        self.gespeichert[feld_id] = wert
        return {"status": "ok"}


def schritt(nachricht, llm, speicher=None, antworten=None, **optionen):
    speicher = speicher if speicher is not None else Speicher()
    return schritt_ausfuehren(
        nachricht, FELDER, antworten or {}, [], HEUTE, llm, speicher, **optionen
    )


def test_liest_mehrere_angaben_und_speichert_sie():
    llm = MockLLM([json.dumps({"gewicht": 70, "koerpergroesse": 180}), "Schön!"])
    speicher = Speicher()
    ergebnis = schritt("Ich wiege 70 kg und bin 1,80 m groß", llm, speicher)
    assert speicher.gespeichert == {"gewicht": 70, "koerpergroesse": 180}
    assert ergebnis["erkannt"] == {"gewicht": 70, "koerpergroesse": 180}
    assert ergebnis["abgelehnt"] == {}
    assert ergebnis["antwort"] == "Schön!"


def test_zwei_aufrufe_erst_json_dann_text():
    llm = MockLLM(["{}", "Antwort"])
    schritt("Hallo zusammen", llm)
    assert llm.json_modi == [True, False]
    assert llm.aufrufe == [[{"role": "user", "content": "Hallo zusammen"}]] * 2


def test_extraktion_kennt_aktuelle_frage_und_datum():
    llm = MockLLM(["{}", "x"])
    schritt("70", llm)
    assert "„Gewicht (kg)“" in llm.anweisungen[0]
    assert "Heutiges Datum: 17.11.2026" in llm.anweisungen[0]


def test_ungueltige_werte_werden_nicht_gespeichert_und_abgelehnt():
    llm = MockLLM([json.dumps({"gewicht": 700}), "Bitte nochmal"])
    speicher = Speicher()
    ergebnis = schritt("Ich wiege 700 kg", llm, speicher)
    assert speicher.gespeichert == {}
    assert ergebnis["abgelehnt"] == {"gewicht": "Der Wert darf höchstens 300 sein."}
    assert "Gewicht (kg): Der Wert darf höchstens 300 sein." in llm.anweisungen[1]


def test_speicherfehler_wird_zur_ablehnung():
    llm = MockLLM([json.dumps({"gewicht": 70}), "x"])
    speicher = Speicher({"gewicht": {"fehler": "Nicht gespeichert"}})
    ergebnis = schritt("70 kg", llm, speicher)
    assert ergebnis["erkannt"] == {}
    assert ergebnis["abgelehnt"] == {"gewicht": "Nicht gespeichert"}


def test_sperre_beendet_den_schritt_ohne_zweite_ki_anfrage():
    llm = MockLLM([json.dumps({"gewicht": 70}), "x"])
    speicher = Speicher({"gewicht": {"gesperrt": True}})
    ergebnis = schritt("70 kg", llm, speicher)
    assert ergebnis == {"gesperrt": True}
    assert len(llm.aufrufe) == 1


def test_kaputtes_json_speichert_nichts_und_antwortet_trotzdem():
    llm = MockLLM(["das ist kein json", "Magst du es nochmal sagen?"])
    speicher = Speicher()
    ergebnis = schritt("irgendwas", llm, speicher)
    assert speicher.gespeichert == {}
    assert ergebnis["antwort"] == "Magst du es nochmal sagen?"


def test_offene_felder_sind_die_naechsten_zwei_ohne_erkannte():
    llm = MockLLM([json.dumps({"gewicht": 70}), "x"])
    ergebnis = schritt("70 kg", llm)
    assert [f["field_id"] for f in ergebnis["offene"]] == ["koerpergroesse", "email"]
    assert ergebnis["fertig"] is False


def test_antwortanweisung_nennt_erkanntes_und_offenes():
    llm = MockLLM([json.dumps({"gewicht": 70}), "x"])
    schritt("70 kg", llm)
    assert "- Gewicht: 70 kg" in llm.anweisungen[1]
    assert "„Körpergröße (cm)“" in llm.anweisungen[1]


def test_fortschritt_und_sedcard():
    llm = MockLLM([json.dumps({"gewicht": 70}), "x"])
    ergebnis = schritt("70 kg", llm)
    assert ergebnis["fortschritt"] == 25
    assert ergebnis["sedcard"] == [{"field_id": "gewicht", "label": "Gewicht", "werte": ["70 kg"]}]


def test_bereits_bekannte_antworten_zaehlen_mit():
    llm = MockLLM(["{}", "x"])
    ergebnis = schritt("hm", llm, antworten={"gewicht": 70})
    assert ergebnis["fortschritt"] == 25
    assert [f["field_id"] for f in ergebnis["offene"]] == ["koerpergroesse", "email"]


def test_freiwilliges_feld_wird_als_freiwillig_gefragt():
    llm = MockLLM(["{}", "x"])
    antworten = {"gewicht": 70, "koerpergroesse": 180, "email": "a@b.de"}
    ergebnis = schritt("hm", llm, antworten=antworten)
    assert [f["field_id"] for f in ergebnis["offene"]] == ["beruf"]
    assert "„Beruf“ (freiwillig)" in llm.anweisungen[1]


def test_alles_beantwortet_ist_fertig_mit_abschied():
    llm = MockLLM([json.dumps({"beruf": "Fotograf"}), "Danke!"])
    antworten = {"gewicht": 70, "koerpergroesse": 180, "email": "a@b.de"}
    ergebnis = schritt("Ich bin Fotograf", llm, antworten=antworten)
    assert ergebnis["fertig"] is True
    assert ergebnis["fortschritt"] == 100
    assert "Alle Angaben sind vollständig" in llm.anweisungen[1]


def test_anfang_liest_nichts_und_begruesst():
    llm = MockLLM(["Willkommen!"])
    speicher = Speicher()
    ergebnis = schritt("Hallo", llm, speicher, anfang=True)
    assert llm.json_modi == [False]
    assert speicher.gespeichert == {}
    assert ergebnis["antwort"] == "Willkommen!"
    assert ergebnis["fortschritt"] == 0
    assert [f["field_id"] for f in ergebnis["offene"]] == ["gewicht", "koerpergroesse"]
    assert "Begrüße sie herzlich" in llm.anweisungen[0]


def test_anzahl_der_fragen_ist_einstellbar():
    llm = MockLLM(["{}", "x"])
    ergebnis = schritt("hm", llm, anzahl=3)
    assert len(ergebnis["offene"]) == 3


# ---------- ohne Lesen (Auswahl per Schaltfläche) ----------


def test_ohne_lesen_ruft_die_ki_nur_einmal_ohne_json():
    llm = MockLLM(["Gut gewählt!"])
    speicher = Speicher()
    ergebnis = schritt("Haarfarbe: braun", llm, speicher, lesen=False)
    assert llm.json_modi == [False]
    assert speicher.gespeichert == {}
    assert ergebnis["antwort"] == "Gut gewählt!"
    assert "persönlich auf die Nachricht" in llm.anweisungen[0]
    assert "Begrüße sie herzlich" not in llm.anweisungen[0]


def test_ergebnis_enthaelt_die_ergaenzten_antworten():
    llm = MockLLM([json.dumps({"gewicht": 70}), "x"])
    ergebnis = schritt("70 kg", llm, antworten={"email": "a@b.de"})
    assert ergebnis["antworten"] == {"email": "a@b.de", "gewicht": 70}


# ---------- Status ohne KI ----------


def test_status_zeigt_fortschritt_karte_und_naechste_fragen():
    ergebnis = status_bauen(FELDER, {"gewicht": 70}, [], HEUTE)
    assert ergebnis["fortschritt"] == 25
    assert ergebnis["sedcard"] == [{"field_id": "gewicht", "label": "Gewicht", "werte": ["70 kg"]}]
    assert [f["field_id"] for f in ergebnis["offene"]] == ["koerpergroesse", "email"]
    assert ergebnis["fertig"] is False
    assert ergebnis["antworten"] == {"gewicht": 70}


def test_status_fertig_wenn_nichts_offen():
    antworten = {"gewicht": 70, "koerpergroesse": 180, "email": "a@b.de"}
    ergebnis = status_bauen(FELDER, antworten, ["beruf"], HEUTE)
    assert ergebnis["fertig"] is True
    assert ergebnis["offene"] == []
    assert ergebnis["fortschritt"] == 100


# ---------- nach einer Ablehnung ----------


def test_nach_ablehnung_wird_nur_die_abgelehnte_angabe_erfragt():
    llm = MockLLM([json.dumps({"koerpergroesse": 900}), "Bitte korrigieren"])
    ergebnis = schritt("Ich bin 9 m groß", llm)
    assert [f["field_id"] for f in ergebnis["offene"]] == ["koerpergroesse"]
    frage_teil = llm.anweisungen[1].split("Offene Angaben")[1]
    assert "„Körpergröße (cm)“" in frage_teil
    assert "„Gewicht (kg)“" not in frage_teil
    assert ergebnis["fertig"] is False


def test_ohne_ablehnung_kommen_die_naechsten_angaben_in_schema_reihenfolge():
    llm = MockLLM(["{}", "Antwort"])
    ergebnis = schritt("Hallo", llm)
    assert [f["field_id"] for f in ergebnis["offene"]] == ["gewicht", "koerpergroesse"]