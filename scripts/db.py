"""Database connection helpers."""

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text  # noqa: F401 — used in get_engine_with_fallback
from sqlalchemy.engine import Engine

ROOT = Path(__file__).resolve().parents[1]


def load_env() -> None:
    env_path = ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    else:
        load_dotenv(ROOT / ".env.example")


def get_engine() -> Engine:
    load_env()
    sqlite_path = os.getenv("SQLITE_PATH", "").strip()
    if sqlite_path or os.getenv("USE_SQLITE", "").lower() in ("1", "true", "yes"):
        path = sqlite_path or str(ROOT / "data" / "churn.db")
        return create_engine(f"sqlite:///{path}")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "churn_db")
    user = os.getenv("POSTGRES_USER", "churn_user")
    password = os.getenv("POSTGRES_PASSWORD", "churn_pass")
    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url)


def get_engine_with_fallback() -> Engine:
    """Prefer PostgreSQL; use SQLite if DB is not running (local dev / interview demo)."""
    if os.getenv("USE_SQLITE", "").lower() in ("1", "true", "yes"):
        return get_engine()
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return engine
    except Exception:
        sqlite_file = ROOT / "data" / "churn.db"
        print(f"PostgreSQL unavailable. Using SQLite: {sqlite_file}")
        return create_engine(f"sqlite:///{sqlite_file}")


def run_sql_file(engine: Engine, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
