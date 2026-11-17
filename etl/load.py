from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOAD_ORDER = (
    "dim_date",
    "dim_product",
    "dim_customer",
    "dim_reseller",
    "dim_territory",
    "dim_employee",
    "dim_promotion",
    "dim_currency_rate",
    "fact_internet_sales",
    "fact_reseller_sales",
)

TRUNCATE_TABLES = ", ".join(reversed(LOAD_ORDER))


def create_target_schema(engine: Engine) -> None:
    schema_sql = (PROJECT_ROOT / "sql" / "target_schema.sql").read_text(
        encoding="utf-8"
    )
    with engine.begin() as connection:
        for statement in schema_sql.split(";"):
            if statement.strip():
                connection.exec_driver_sql(statement)


def load_full_refresh(
    engine: Engine, datasets: dict[str, pd.DataFrame]
) -> dict[str, int]:
    missing = set(LOAD_ORDER) - set(datasets)
    if missing:
        raise ValueError(f"Missing datasets required for loading: {sorted(missing)}")

    counts: dict[str, int] = {}
    with engine.begin() as connection:
        connection.execute(
            text(f"TRUNCATE TABLE {TRUNCATE_TABLES} RESTART IDENTITY")
        )
        for table_name in LOAD_ORDER:
            frame = datasets[table_name]
            if not frame.empty:
                frame.to_sql(
                    table_name,
                    con=connection,
                    if_exists="append",
                    index=False,
                    chunksize=1000,
                    method="multi",
                )
            counts[table_name] = len(frame)
    return counts
