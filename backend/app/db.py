from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from app.config import settings

url = URL.create(
    drivername="mysql+pymysql",
    username=settings.mariadb_user,
    password=settings.mariadb_password,
    host=settings.db_host,
    port=settings.db_port,
    database=settings.mariadb_database,
    query={"charset": "utf8mb4"},
)

engine = create_engine(url, pool_pre_ping=True)


def check_connection() -> bool:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return True