from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_DATEI = Path(__file__).resolve().parents[2] / ".env"
STANDARD_FOTO_ORDNER = Path(__file__).resolve().parents[1] / "uploads"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_DATEI, env_file_encoding="utf-8", extra="ignore"
    )

    mariadb_database: str
    mariadb_user: str
    mariadb_password: str
    db_host: str = "127.0.0.1"
    db_port: int = 3307
    llm_anbieter: str = "mock"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.1-flash-lite"
    bmi_limit: float = 50.0
    foto_ordner: Path = STANDARD_FOTO_ORDNER
    nominatim_url: str = "https://nominatim.openstreetmap.org/reverse"
    nominatim_user_agent: str = "StarboxxScout/1.0 (Starboxx GmbH & Co. KG)"
    cors_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:5500,http://127.0.0.1:5500,http://localhost:3000"
    )


settings = Settings()