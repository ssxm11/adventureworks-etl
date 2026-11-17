import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection


SALES_LINES_QUERY = """
SELECT
    soh.SalesOrderID AS sales_order_id,
    soh.SalesOrderNumber AS sales_order_number,
    sod.SalesOrderDetailID AS sales_order_detail_id,
    soh.OrderDate AS order_date,
    soh.DueDate AS due_date,
    soh.ShipDate AS ship_date,
    soh.OnlineOrderFlag AS online_order_flag,
    soh.CustomerID AS customer_id,
    c.PersonID AS person_id,
    c.AccountNumber AS account_number,
    cp.FirstName AS first_name,
    cp.MiddleName AS middle_name,
    cp.LastName AS last_name,
    c.StoreID AS store_id,
    st.Name AS reseller_name,
    soh.SalesPersonID AS employee_id,
    ep.FirstName AS employee_first_name,
    ep.MiddleName AS employee_middle_name,
    ep.LastName AS employee_last_name,
    soh.TerritoryID AS territory_id,
    ter.Name AS territory_name,
    ter.CountryRegionCode AS country_code,
    ter.[Group] AS territory_group,
    p.ProductID AS product_id,
    p.Name AS product_name,
    p.ProductNumber AS product_number,
    p.Color AS product_color,
    p.StandardCost AS standard_cost,
    p.ListPrice AS list_price,
    p.Size AS product_size,
    psc.Name AS subcategory_name,
    pc.Name AS category_name,
    sod.OrderQty AS order_quantity,
    sod.UnitPrice AS unit_price,
    sod.UnitPriceDiscount AS unit_price_discount,
    sod.LineTotal AS line_total,
    so.SpecialOfferID AS promotion_id,
    so.Description AS promotion_description,
    so.Type AS promotion_type,
    so.Category AS promotion_category,
    so.DiscountPct AS promotion_discount_pct,
    so.StartDate AS promotion_start_date,
    so.EndDate AS promotion_end_date,
    soh.CurrencyRateID AS currency_rate_id,
    cr.FromCurrencyCode AS currency_from_code,
    cr.ToCurrencyCode AS currency_to_code,
    cr.CurrencyRateDate AS currency_rate_date,
    cr.AverageRate AS currency_average_rate,
    cr.EndOfDayRate AS currency_end_of_day_rate
FROM Sales.SalesOrderHeader AS soh
JOIN Sales.SalesOrderDetail AS sod
    ON sod.SalesOrderID = soh.SalesOrderID
JOIN Sales.Customer AS c
    ON c.CustomerID = soh.CustomerID
LEFT JOIN Person.Person AS cp
    ON cp.BusinessEntityID = c.PersonID
LEFT JOIN Sales.Store AS st
    ON st.BusinessEntityID = c.StoreID
LEFT JOIN HumanResources.Employee AS emp
    ON emp.BusinessEntityID = soh.SalesPersonID
LEFT JOIN Person.Person AS ep
    ON ep.BusinessEntityID = emp.BusinessEntityID
LEFT JOIN Sales.SalesTerritory AS ter
    ON ter.TerritoryID = soh.TerritoryID
JOIN Production.Product AS p
    ON p.ProductID = sod.ProductID
LEFT JOIN Production.ProductSubcategory AS psc
    ON psc.ProductSubcategoryID = p.ProductSubcategoryID
LEFT JOIN Production.ProductCategory AS pc
    ON pc.ProductCategoryID = psc.ProductCategoryID
JOIN Sales.SpecialOffer AS so
    ON so.SpecialOfferID = sod.SpecialOfferID
LEFT JOIN Sales.CurrencyRate AS cr
    ON cr.CurrencyRateID = soh.CurrencyRateID
WHERE soh.OnlineOrderFlag = 1
   OR (soh.OnlineOrderFlag = 0 AND c.StoreID IS NOT NULL);
"""


def extract_sales_lines(connection: Connection) -> pd.DataFrame:
    """Extract internet and store-backed reseller order lines from AdventureWorks OLTP."""
    return pd.read_sql_query(text(SALES_LINES_QUERY), connection)
