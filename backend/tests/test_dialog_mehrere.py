from app.dialog import next_field, next_fields

A = {"field_id": "a", "type": "text"}
B = {"field_id": "b", "type": "text"}
C = {"field_id": "c", "type": "text"}
D = {"field_id": "d", "type": "text", "depends_on": "a"}


def ids(felder):
    return [f["field_id"] for f in felder]


def test_liefert_die_naechsten_offenen_felder_in_reihenfolge():
    assert ids(next_fields([A, B, C], {}, anzahl=2)) == ["a", "b"]


def test_standard_sind_zwei_felder():
    assert ids(next_fields([A, B, C], {})) == ["a", "b"]


def test_beantwortete_und_uebersprungene_felder_fehlen():
    assert ids(next_fields([A, B, C], {"a": 1}, uebersprungen=["b"])) == ["c"]


def test_nicht_anwendbare_felder_fehlen():
    assert ids(next_fields([A, D, B], {}, anzahl=3)) == ["a", "b"]
    assert ids(next_fields([A, D, B], {"a": 1}, anzahl=3)) == ["d", "b"]


def test_nichts_offen_ist_leere_liste():
    assert next_fields([A], {"a": 1}) == []


def test_erstes_feld_ist_wie_next_field():
    felder = [A, B, C]
    assert next_fields(felder, {"a": 1})[0] is next_field(felder, {"a": 1})