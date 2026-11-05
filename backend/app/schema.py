import json
from pathlib import Path

SCHEMA_PATH = Path(__file__).parent / "feldschema.json"


def load_schema() -> dict:
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def get_fields(schema: dict) -> dict[str, dict]:
    """Alle Felder (fields + sitzung.fields), Schlüssel = field_id."""
    alle = schema["fields"] + schema["sitzung"]["fields"]
    return {f["field_id"]: f for f in alle}