import argparse

from etl.config import build_engines
from etl.extract import extract_sales_lines
from etl.load import create_target_schema, load_full_refresh
from etl.transform import transform_sales


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the AdventureWorks Internet and Reseller Sales datamarts."
    )
    parser.add_argument(
        "--full-refresh",
        action="store_true",
        help="Replace the ETL-owned PostgreSQL datamart tables before loading.",
    )
    args = parser.parse_args()
    if not args.full_refresh:
        parser.error("Run with --full-refresh; incremental loading is not implemented.")

    source_engine = None
    target_engine = None
    try:
        source_engine, target_engine = build_engines()
        create_target_schema(target_engine)

        with source_engine.connect() as connection:
            sales_lines = extract_sales_lines(connection)
        datasets = transform_sales(sales_lines)
        counts = load_full_refresh(target_engine, datasets)

        print("AdventureWorks datamarts loaded successfully:")
        for table_name, count in counts.items():
            print(f"  {table_name}: {count:,} rows")
    finally:
        if source_engine is not None:
            source_engine.dispose()
        if target_engine is not None:
            target_engine.dispose()


if __name__ == "__main__":
    main()
