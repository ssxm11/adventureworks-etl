CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL,
    month SMALLINT NOT NULL,
    month_name VARCHAR(12) NOT NULL,
    day SMALLINT NOT NULL,
    day_of_week SMALLINT NOT NULL,
    day_name VARCHAR(12) NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_id INTEGER PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    product_number VARCHAR(25) NOT NULL,
    product_color VARCHAR(15),
    product_size VARCHAR(5),
    standard_cost NUMERIC(19, 4) NOT NULL,
    list_price NUMERIC(19, 4) NOT NULL,
    subcategory_name VARCHAR(50),
    category_name VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id INTEGER PRIMARY KEY,
    person_id INTEGER,
    account_number VARCHAR(10) NOT NULL,
    first_name VARCHAR(50),
    middle_name VARCHAR(50),
    last_name VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS dim_reseller (
    reseller_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL UNIQUE,
    account_number VARCHAR(10) NOT NULL,
    reseller_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_territory (
    territory_id INTEGER PRIMARY KEY,
    territory_name VARCHAR(50) NOT NULL,
    country_code VARCHAR(3) NOT NULL,
    territory_group VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_employee (
    employee_id INTEGER PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    middle_name VARCHAR(50),
    last_name VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_promotion (
    promotion_id INTEGER PRIMARY KEY,
    description VARCHAR(255) NOT NULL,
    promotion_type VARCHAR(50) NOT NULL,
    promotion_category VARCHAR(50) NOT NULL,
    discount_pct NUMERIC(9, 6) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_currency_rate (
    currency_rate_id INTEGER PRIMARY KEY,
    from_currency_code CHAR(3) NOT NULL,
    to_currency_code CHAR(3) NOT NULL,
    rate_date DATE NOT NULL,
    average_rate NUMERIC(19, 8) NOT NULL,
    end_of_day_rate NUMERIC(19, 8) NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_internet_sales (
    sales_order_detail_id INTEGER PRIMARY KEY,
    sales_order_id INTEGER NOT NULL,
    sales_order_number VARCHAR(25) NOT NULL,
    order_date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    due_date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    ship_date_key INTEGER REFERENCES dim_date(date_key),
    customer_id INTEGER NOT NULL REFERENCES dim_customer(customer_id),
    product_id INTEGER NOT NULL REFERENCES dim_product(product_id),
    territory_id INTEGER REFERENCES dim_territory(territory_id),
    promotion_id INTEGER NOT NULL REFERENCES dim_promotion(promotion_id),
    currency_rate_id INTEGER REFERENCES dim_currency_rate(currency_rate_id),
    order_quantity SMALLINT NOT NULL,
    unit_price NUMERIC(19, 4) NOT NULL,
    discount_pct NUMERIC(9, 6) NOT NULL,
    discount_amount NUMERIC(19, 6) NOT NULL,
    sales_amount NUMERIC(19, 6) NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_reseller_sales (
    sales_order_detail_id INTEGER PRIMARY KEY,
    sales_order_id INTEGER NOT NULL,
    sales_order_number VARCHAR(25) NOT NULL,
    order_date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    due_date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    ship_date_key INTEGER REFERENCES dim_date(date_key),
    reseller_id INTEGER NOT NULL REFERENCES dim_reseller(reseller_id),
    employee_id INTEGER REFERENCES dim_employee(employee_id),
    product_id INTEGER NOT NULL REFERENCES dim_product(product_id),
    territory_id INTEGER REFERENCES dim_territory(territory_id),
    promotion_id INTEGER NOT NULL REFERENCES dim_promotion(promotion_id),
    currency_rate_id INTEGER REFERENCES dim_currency_rate(currency_rate_id),
    order_quantity SMALLINT NOT NULL,
    unit_price NUMERIC(19, 4) NOT NULL,
    discount_pct NUMERIC(9, 6) NOT NULL,
    discount_amount NUMERIC(19, 6) NOT NULL,
    sales_amount NUMERIC(19, 6) NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_fact_internet_sales_order
    ON fact_internet_sales (sales_order_id);
CREATE INDEX IF NOT EXISTS ix_fact_reseller_sales_order
    ON fact_reseller_sales (sales_order_id);
