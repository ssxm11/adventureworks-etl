# AdventureWorks Sales ETL

ETL para construir en PostgreSQL dos datamarts desde la base operacional
`AdventureWorks2025` de SQL Server:

- ventas por Internet (`fact_internet_sales`);
- ventas por revendedores (`fact_reseller_sales`).

`AdventureWorksDW2025` ya es una bodega de datos de ejemplo. Este proceso no la
usa como origen: parte de `AdventureWorks2025` y crea su propio modelo destino.

## Granularidad y medidas

Cada fila de las dos tablas de hechos representa **una línea de detalle de una
orden** (`Sales.SalesOrderDetail`). La clave de la línea original se conserva en
`sales_order_detail_id`.

Medidas de ambos hechos:

| Medida | Significado | Aditiva |
| --- | --- | --- |
| `order_quantity` | Unidades vendidas en la línea | Sí |
| `sales_amount` | Importe de la línea después del descuento (`LineTotal`) | Sí |
| `discount_amount` | `OrderQty * UnitPrice * UnitPriceDiscount` | Sí |
| `unit_price` | Precio unitario de la línea | No; no sumar |
| `discount_pct` | Porcentaje de descuento de la línea | No; no sumar |

No se cargan `SubTotal`, impuestos ni flete del encabezado como medidas de línea:
repetirlos en cada detalle duplicaría los importes al agregarlos.

## Dimensiones

Ambos hechos comparten:

- `dim_date`: fecha de orden, vencimiento y envío; el envío puede ser nulo.
- `dim_product`: producto, subcategoría y categoría.
- `dim_territory`: territorio de ventas.
- `dim_promotion`: oferta aplicada a la línea.
- `dim_currency_rate`: tasa de cambio del encabezado; es nula cuando la orden no
  tiene `CurrencyRateID`.

Dimensiones específicas:

- `dim_customer`: cliente de las ventas por Internet y sus datos de persona.
- `dim_reseller`: tienda asociada al cliente revendedor.
- `dim_employee`: vendedor asociado a las ventas por revendedor.

Se usan las claves de negocio de AdventureWorks como claves primarias de las
dimensiones, y las claves de fecha tienen formato `AAAAMMDD`. Esto facilita
seguir cada registro hasta su origen; una evolución posible sería agregar
claves sustitutas e historial tipo SCD.

## Preparación

Se requiere Python 3.10 o posterior.

1. Restaura `AdventureWorks2025.bak` en SQL Server. La base operacional debe
   llamarse `AdventureWorks2025` (o configura otro nombre en `.env`).
2. Crea una base vacía en PostgreSQL, por ejemplo `adventureworks_dm`.
3. Instala el controlador ODBC de SQL Server y verifica que el nombre configurado
   en `MSSQL_DRIVER` coincida con el instalado.
4. Crea un entorno e instala los paquetes:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

5. Copia `.env.example` a `.env` y ajusta la conexión. Por defecto, SQL Server
   usa autenticación integrada de Windows; para autenticación SQL, configura
   ambos `MSSQL_USER` y `MSSQL_PASSWORD`. Configura `PGPASSWORD` para PostgreSQL.

## Ejecución

```powershell
python main.py --full-refresh
```

La primera ejecución crea las tablas destino. `--full-refresh` vacía y recarga
únicamente las diez tablas propiedad de este ETL dentro de la base configurada;
no modifica la base origen. El refresco completo se exige explícitamente porque
todavía no se implementa carga incremental.

## Validación manual

Después de ejecutar, los conteos de filas pueden contrastarse con el origen:

```sql
-- SQL Server: líneas de Internet incluidas en el ETL
SELECT COUNT_BIG(*)
FROM Sales.SalesOrderHeader AS h
JOIN Sales.SalesOrderDetail AS d ON d.SalesOrderID = h.SalesOrderID
WHERE h.OnlineOrderFlag = 1;

-- SQL Server: líneas de revendedores incluidas en el ETL
SELECT COUNT_BIG(*)
FROM Sales.SalesOrderHeader AS h
JOIN Sales.SalesOrderDetail AS d ON d.SalesOrderID = h.SalesOrderID
JOIN Sales.Customer AS c ON c.CustomerID = h.CustomerID
WHERE h.OnlineOrderFlag = 0 AND c.StoreID IS NOT NULL;
```

Las consultas del origen y el ETL aplican los mismos filtros. El archivo
`sql/target_schema.sql` documenta las columnas y relaciones del modelo destino.

## Pruebas

```powershell
python -m unittest discover -s tests
```

#### por: Esteban Samuel Córdoba Narváez