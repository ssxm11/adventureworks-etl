import pandas as pd


DATE_COLUMNS = (
    "order_date",
    "due_date",
    "ship_date",
    "promotion_start_date",
    "promotion_end_date",
    "currency_rate_date",
)


def _integer_values(values: pd.Series) -> pd.Series:
    return values.map(lambda value: None if pd.isna(value) else int(value))


def _dimension(
    sales: pd.DataFrame, key: str, columns: list[str]
) -> pd.DataFrame:
    dimension = sales.loc[sales[key].notna(), columns].drop_duplicates(key).copy()
    dimension[key] = _integer_values(dimension[key])
    return dimension.reset_index(drop=True)


def _date_dimension(sales: pd.DataFrame) -> pd.DataFrame:
    dates = pd.concat(
        [sales[column] for column in ("order_date", "due_date", "ship_date")],
        ignore_index=True,
    ).dropna()
    dates = pd.DatetimeIndex(dates.unique()).sort_values()
    date_series = pd.Series(dates)

    return pd.DataFrame(
        {
            "date_key": date_series.dt.strftime("%Y%m%d").astype("int64"),
            "full_date": date_series.dt.date,
            "year": date_series.dt.year,
            "quarter": date_series.dt.quarter,
            "month": date_series.dt.month,
            "month_name": date_series.dt.month_name(),
            "day": date_series.dt.day,
            "day_of_week": date_series.dt.dayofweek,
            "day_name": date_series.dt.day_name(),
            "is_weekend": date_series.dt.dayofweek >= 5,
        }
    )


def _date_keys(values: pd.Series) -> pd.Series:
    formatted = pd.to_datetime(values).dt.strftime("%Y%m%d")
    return formatted.map(lambda value: None if pd.isna(value) else int(value))


def _fact(sales: pd.DataFrame) -> pd.DataFrame:
    quantity = pd.to_numeric(sales["order_quantity"], errors="raise")
    unit_price = pd.to_numeric(sales["unit_price"], errors="raise")
    discount_pct = pd.to_numeric(sales["unit_price_discount"], errors="raise")

    fact = pd.DataFrame(
        {
            "sales_order_id": _integer_values(sales["sales_order_id"]),
            "sales_order_detail_id": _integer_values(sales["sales_order_detail_id"]),
            "sales_order_number": sales["sales_order_number"],
            "order_date_key": _date_keys(sales["order_date"]),
            "due_date_key": _date_keys(sales["due_date"]),
            "ship_date_key": _date_keys(sales["ship_date"]),
            "product_id": _integer_values(sales["product_id"]),
            "territory_id": _integer_values(sales["territory_id"]),
            "promotion_id": _integer_values(sales["promotion_id"]),
            "currency_rate_id": _integer_values(sales["currency_rate_id"]),
            "order_quantity": quantity,
            "unit_price": unit_price,
            "discount_pct": discount_pct,
            "discount_amount": (quantity * unit_price * discount_pct).round(4),
            "sales_amount": pd.to_numeric(sales["line_total"], errors="raise"),
        }
    )
    return fact


def transform_sales(sales: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Split order lines and construct dimensions and facts for both datamarts."""
    sales = sales.copy()
    for column in DATE_COLUMNS:
        sales[column] = pd.to_datetime(sales[column])

    internet = sales.loc[sales["online_order_flag"] == 1].copy()
    reseller = sales.loc[
        (sales["online_order_flag"] == 0) & sales["store_id"].notna()
    ].copy()

    internet_fact = _fact(internet)
    internet_fact["customer_id"] = _integer_values(internet["customer_id"])
    reseller_fact = _fact(reseller)
    reseller_fact["reseller_id"] = _integer_values(reseller["store_id"])
    reseller_fact["employee_id"] = _integer_values(reseller["employee_id"])

    datasets = {
        "dim_date": _date_dimension(sales),
        "dim_product": _dimension(
            sales,
            "product_id",
            [
                "product_id",
                "product_name",
                "product_number",
                "product_color",
                "product_size",
                "standard_cost",
                "list_price",
                "subcategory_name",
                "category_name",
            ],
        ),
        "dim_customer": _dimension(
            internet,
            "customer_id",
            [
                "customer_id",
                "person_id",
                "account_number",
                "first_name",
                "middle_name",
                "last_name",
            ],
        ),
        "dim_reseller": _dimension(
            reseller,
            "store_id",
            ["store_id", "customer_id", "account_number", "reseller_name"],
        ).rename(columns={"store_id": "reseller_id"}),
        "dim_territory": _dimension(
            sales,
            "territory_id",
            ["territory_id", "territory_name", "country_code", "territory_group"],
        ),
        "dim_employee": _dimension(
            reseller,
            "employee_id",
            [
                "employee_id",
                "employee_first_name",
                "employee_middle_name",
                "employee_last_name",
            ],
        ).rename(
            columns={
                "employee_first_name": "first_name",
                "employee_middle_name": "middle_name",
                "employee_last_name": "last_name",
            }
        ),
        "dim_promotion": _dimension(
            sales,
            "promotion_id",
            [
                "promotion_id",
                "promotion_description",
                "promotion_type",
                "promotion_category",
                "promotion_discount_pct",
                "promotion_start_date",
                "promotion_end_date",
            ],
        ).rename(
            columns={
                "promotion_description": "description",
                "promotion_discount_pct": "discount_pct",
                "promotion_start_date": "start_date",
                "promotion_end_date": "end_date",
            }
        ),
        "dim_currency_rate": _dimension(
            sales,
            "currency_rate_id",
            [
                "currency_rate_id",
                "currency_from_code",
                "currency_to_code",
                "currency_rate_date",
                "currency_average_rate",
                "currency_end_of_day_rate",
            ],
        ).rename(
            columns={
                "currency_from_code": "from_currency_code",
                "currency_to_code": "to_currency_code",
                "currency_rate_date": "rate_date",
                "currency_average_rate": "average_rate",
                "currency_end_of_day_rate": "end_of_day_rate",
            }
        ),
        "fact_internet_sales": internet_fact,
        "fact_reseller_sales": reseller_fact,
    }

    for table_name, columns in {
        "dim_promotion": ["start_date", "end_date"],
        "dim_currency_rate": ["rate_date"],
    }.items():
        for column in columns:
            datasets[table_name][column] = pd.to_datetime(
                datasets[table_name][column]
            ).dt.date

    datasets["dim_customer"]["person_id"] = _integer_values(
        datasets["dim_customer"]["person_id"]
    )

    return datasets
