import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, URL


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def _optional_port(name: str) -> int | None:
    value = os.getenv(name)
    if not value:
        return None
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be a valid port number.") from exc


def build_engines() -> tuple[Engine, Engine]:
    """Create the SQL Server source and PostgreSQL destination engines."""
    mssql_user = os.getenv("MSSQL_USER")
    mssql_password = os.getenv("MSSQL_PASSWORD")
    if bool(mssql_user) != bool(mssql_password):
        raise ValueError("Set both MSSQL_USER and MSSQL_PASSWORD, or neither.")

    mssql_query = {
        "driver": os.getenv("MSSQL_DRIVER", "ODBC Driver 18 for SQL Server"),
        "TrustServerCertificate": "yes",
    }
    if not mssql_user:
        mssql_query["trusted_connection"] = "yes"

    source_url = URL.create(
        "mssql+pyodbc",
        username=mssql_user or None,
        password=mssql_password or None,
        host=os.getenv("MSSQL_SERVER", "localhost"),
        port=_optional_port("MSSQL_PORT"),
        database=os.getenv("MSSQL_DATABASE", "AdventureWorks2025"),
        query=mssql_query,
    )

    pg_password = os.getenv("PGPASSWORD")
    if not pg_password:
        raise ValueError("Set PGPASSWORD in the .env file for the PostgreSQL destination.")

    target_url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("PGUSER", "postgres"),
        password=pg_password,
        host=os.getenv("PGHOST", "localhost"),
        port=_optional_port("PGPORT") or 5432,
        database=os.getenv("PGDATABASE", "adventureworks_dm"),
    )

    return (
        create_engine(source_url, pool_pre_ping=True),
        create_engine(target_url, pool_pre_ping=True),
    )
