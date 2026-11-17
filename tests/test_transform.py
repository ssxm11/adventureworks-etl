import unittest

import pandas as pd

from etl.transform import transform_sales


def sales_line(
    *,
    online_order_flag: int,
    sales_order_detail_id: int,
    customer_id: int,
    store_id: int | None,
    employee_id: int | None,
    currency_rate_id: int | None,
) -> dict:
    return {
        "sales_order_id": sales_order_detail_id // 100,
        "sales_order_number": f"SO-{sales_order_detail_id}",
        "sales_order_detail_id": sales_order_detail_id,
        "order_date": "2025-01-02",
        "due_date": "2025-01-05",
        "ship_date": None,
        "online_order_flag": online_order_flag,
        "customer_id": customer_id,
        "person_id": customer_id + 100,
        "account_number": f"AC-{customer_id}",
        "first_name": "Ada",
        "middle_name": None,
        "last_name": "Lovelace",
        "store_id": store_id,
        "reseller_name": "Bike Store" if store_id else None,
        "employee_id": employee_id,
        "employee_first_name": "Grace" if employee_id else None,
        "employee_middle_name": None,
        "employee_last_name": "Hopper" if employee_id else None,
        "territory_id": 1,
        "territory_name": "Northwest",
        "country_code": "US",
        "territory_group": "North America",
        "product_id": 10,
        "product_name": "Road Bike",
        "product_number": "BK-RXX-01",
        "product_color": "Red",
        "standard_cost": 100.0,
        "list_price": 200.0,
        "product_size": None,
        "subcategory_name": "Road Bikes",
        "category_name": "Bikes",
        "order_quantity": 2,
        "unit_price": 20.0,
        "unit_price_discount": 0.1,
        "line_total": 36.0,
        "promotion_id": 1,
        "promotion_description": "No Discount",
        "promotion_type": "No Discount",
        "promotion_category": "No Discount",
        "promotion_discount_pct": 0.0,
        "promotion_start_date": "2024-01-01",
        "promotion_end_date": "2026-01-01",
        "currency_rate_id": currency_rate_id,
        "currency_from_code": "EUR" if currency_rate_id else None,
        "currency_to_code": "USD" if currency_rate_id else None,
        "currency_rate_date": "2025-01-01" if currency_rate_id else None,
        "currency_average_rate": 1.1 if currency_rate_id else None,
        "currency_end_of_day_rate": 1.2 if currency_rate_id else None,
    }


class TransformSalesTests(unittest.TestCase):
    def test_splits_lines_and_calculates_additive_measures(self) -> None:
        source = pd.DataFrame(
            [
                sales_line(
                    online_order_flag=1,
                    sales_order_detail_id=101,
                    customer_id=11,
                    store_id=None,
                    employee_id=None,
                    currency_rate_id=None,
                ),
                sales_line(
                    online_order_flag=0,
                    sales_order_detail_id=201,
                    customer_id=22,
                    store_id=202,
                    employee_id=30,
                    currency_rate_id=40,
                ),
                sales_line(
                    online_order_flag=0,
                    sales_order_detail_id=301,
                    customer_id=33,
                    store_id=None,
                    employee_id=None,
                    currency_rate_id=None,
                ),
            ]
        )

        datasets = transform_sales(source)

        self.assertEqual(len(datasets["fact_internet_sales"]), 1)
        self.assertEqual(len(datasets["fact_reseller_sales"]), 1)
        self.assertEqual(datasets["dim_customer"]["customer_id"].tolist(), [11])
        self.assertEqual(datasets["dim_reseller"]["reseller_id"].tolist(), [202])
        self.assertEqual(
            list(datasets["dim_employee"].columns),
            ["employee_id", "first_name", "middle_name", "last_name"],
        )
        self.assertIn("description", datasets["dim_promotion"].columns)
        self.assertIn("rate_date", datasets["dim_currency_rate"].columns)
        self.assertEqual(
            datasets["fact_internet_sales"].iloc[0]["discount_amount"], 4.0
        )
        self.assertEqual(datasets["fact_internet_sales"].iloc[0]["sales_amount"], 36.0)
        self.assertIsNone(datasets["fact_internet_sales"].iloc[0]["ship_date_key"])
        self.assertEqual(
            datasets["fact_reseller_sales"].iloc[0]["currency_rate_id"], 40
        )


if __name__ == "__main__":
    unittest.main()
