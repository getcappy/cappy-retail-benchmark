# Contoso ICL analytics

Use the connected Doris database and the available table documents under `/tables/`. The full set of 100 verified question–SQL pairs follows below.

The following are verified question-SQL examples from the same database.

Do not copy an entire example query merely because its question looks similar.
Instead, learn reusable analytical knowledge from the examples, including:
business concepts, table selection, join keys, metric calculations, filtering,
time handling, aggregation grain, and result shape.

Analyze the current question independently. Apply only knowledge that is
relevant to its requested measures, population, dimensions, and time period.
Treat dates, entity values, thresholds, limits, and ordering in the examples
as example-specific unless they are justified by the current question.
Verify the final answer against the actual database.

## Answering questions

- For read-only analysis, when multiple interpretations are plausible, proceed with the most likely interpretation based on the question, project context and available data. State your assumption and present alternatives separately when useful. Ask for clarification only when no reasonable assumption allows a meaningful answer.
- Deliver the direct answer first. For lists and detailed results, show the complete primary result before exploring alternatives, even if every entity qualifies. A count or summary cannot replace the list. Label supplementary analyses separately and preserve the original population, calculation and ranking unless you find an error.
- For tables, call display_chart with chart_type="table" and the query_id of the complete result. Let the table paginate, even for large results. Create a file only if requested.
- Before referring to a table or chart, confirm that the display_chart tool call succeeded for that query ID. Never write tool calls, XML tags or tool arguments as a substitute for calling the tool.
- Verify that the headline, rankings and delivered rows all agree with the same full-precision result.

## Examples

### Example 1

Question:
How many products are in the catalog?

SQL:
SELECT COUNT() FROM internal.retail.DimProduct

### Example 2

Question:
What is the total sales amount from online sales?

SQL:
SELECT SUM(SalesAmount) FROM internal.retail.FactOnlineSales

### Example 3

Question:
How many unique customers have made online purchases?

SQL:
SELECT COUNT(DISTINCT CustomerKey) FROM internal.retail.FactOnlineSales

### Example 4

Question:
List all products from the brand Contoso

SQL:
SELECT ProductName FROM internal.retail.DimProduct WHERE BrandName = 'Contoso'

### Example 5

Question:
How many products are there in each product category?

SQL:
SELECT pc.ProductCategoryName, COUNT() AS product_count FROM internal.retail.DimProduct AS p JOIN internal.retail.DimProductSubcategory AS ps ON p.ProductSubcategoryKey = ps.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON ps.ProductCategoryKey = pc.ProductCategoryKey GROUP BY pc.ProductCategoryName

### Example 6

Question:
What were the total online sales in 2009?

SQL:
SELECT SUM(SalesAmount) FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009

### Example 7

Question:
What are the top 10 most expensive products by unit price?

SQL:
SELECT ProductName, UnitPrice FROM internal.retail.DimProduct ORDER BY UnitPrice DESC, ProductName LIMIT 10

### Example 8

Question:
List all employees who are sales people

SQL:
SELECT FirstName, LastName FROM internal.retail.DimEmployee WHERE IsSalesPerson = 'Yes'

### Example 9

Question:
What is the average unit cost across all products?

SQL:
SELECT AVG(UnitCost) FROM internal.retail.DimProduct

### Example 10

Question:
How many stores are currently open?

SQL:
SELECT COUNT() FROM internal.retail.DimStore WHERE Status = 'On' OR CloseDate IS NULL

### Example 11

Question:
Show total sales amount by product category

SQL:
SELECT pc.ProductCategoryName, SUM(s.SalesAmount) AS total_sales FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimProduct AS p ON s.ProductKey = p.ProductKey JOIN internal.retail.DimProductSubcategory AS ps ON p.ProductSubcategoryKey = ps.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON ps.ProductCategoryKey = pc.ProductCategoryKey GROUP BY pc.ProductCategoryName ORDER BY total_sales DESC

### Example 12

Question:
What were the monthly online sales for 2008?

SQL:
SELECT MONTH(DateKey) AS month, SUM(SalesAmount) AS monthly_sales FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2008 GROUP BY month ORDER BY CASE WHEN month IS NULL THEN 1 ELSE 0 END, month

### Example 13

Question:
For each store, show total sales, total sales quantity, and total cost

SQL:
SELECT s.StoreName, SUM(f.SalesAmount) AS total_sales, SUM(f.SalesQuantity) AS total_sales_quantity, SUM(f.TotalCost) AS total_cost FROM internal.retail.FactSales AS f JOIN internal.retail.DimStore AS s ON f.StoreKey = s.StoreKey GROUP BY s.StoreKey, s.StoreName ORDER BY total_sales DESC, CASE WHEN s.StoreName IS NULL THEN 1 ELSE 0 END, s.StoreName

### Example 14

Question:
Which customers have spent more than $10,000 in total?

SQL:
SELECT c.FirstName, c.LastName, SUM(s.SalesAmount) AS total_spent FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimCustomer AS c ON s.CustomerKey = c.CustomerKey GROUP BY c.CustomerKey, c.FirstName, c.LastName HAVING SUM(s.SalesAmount) > 10000

### Example 15

Question:
What are the total online sales by country?

SQL:
SELECT g.RegionCountryName, SUM(s.SalesAmount) AS total_sales FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimCustomer AS c ON s.CustomerKey = c.CustomerKey JOIN internal.retail.DimGeography AS g ON c.GeographyKey = g.GeographyKey GROUP BY g.RegionCountryName ORDER BY total_sales DESC

### Example 16

Question:
Compare total online sales between 2008 and 2009

SQL:
SELECT YEAR(DateKey) AS year, SUM(SalesAmount) AS total_sales FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) IN (2008, 2009) GROUP BY year ORDER BY CASE WHEN year IS NULL THEN 1 ELSE 0 END, year

### Example 17

Question:
What percentage of sales occur on weekends vs weekdays?

SQL:
SELECT d.IsWorkDay, SUM(s.SalesAmount) AS sales, ROUND(SUM(s.SalesAmount) * 100.0 / (SELECT SUM(SalesAmount) FROM internal.retail.FactOnlineSales), 2) AS percentage FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimDate AS d ON s.DateKey = d.DateKey GROUP BY d.IsWorkDay

### Example 18

Question:
What is the total discount amount given by each promotion type?

SQL:
SELECT p.PromotionType, SUM(s.DiscountAmount) AS total_discount FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimPromotion AS p ON s.PromotionKey = p.PromotionKey WHERE p.PromotionKey <> 1 GROUP BY p.PromotionType

### Example 19

Question:
What is the average order value by customer gender?

SQL:
SELECT c.Gender AS gender, SUM(s.SalesAmount) / NULLIF(COUNT(DISTINCT s.SalesOrderNumber), 0) AS average_order_value FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimCustomer AS c ON s.CustomerKey = c.CustomerKey GROUP BY c.Gender ORDER BY average_order_value DESC

### Example 20

Question:
Which products currently have inventory below their safety stock level?

SQL:
/* Current = latest snapshot per store/product; below-safety is judged per store+product, */ /* never by summing OnHandQuantity/SafetyStockQuantity across stores before comparing. */ /* Product-level rollup answers "Which products"; shortfall units are summed only over short stores. */ WITH latest AS (SELECT StoreKey, ProductKey, MAX(DateKey) AS max_date FROM internal.retail.FactInventory GROUP BY StoreKey, ProductKey), short AS (SELECT i.StoreKey, i.ProductKey, i.DateKey, i.OnHandQuantity AS oh, i.SafetyStockQuantity AS ss FROM internal.retail.FactInventory AS i JOIN latest AS l ON i.StoreKey = l.StoreKey AND i.ProductKey = l.ProductKey AND i.DateKey = l.max_date WHERE i.OnHandQuantity < i.SafetyStockQuantity) SELECT s.ProductKey, p.ProductName, COUNT() AS stores_below, SUM(s.ss - s.oh) AS shortfall_units, MIN(s.DateKey) AS oldest_snapshot, MAX(s.DateKey) AS latest_snapshot FROM short AS s JOIN internal.retail.DimProduct AS p ON p.ProductKey = s.ProductKey GROUP BY s.ProductKey, p.ProductName ORDER BY shortfall_units DESC, CASE WHEN s.ProductKey IS NULL THEN 1 ELSE 0 END, s.ProductKey

### Example 21

Question:
What is the current inventory level for each product in each store?

SQL:
WITH latest AS (SELECT StoreKey, ProductKey, MAX(DateKey) AS max_date FROM internal.retail.FactInventory GROUP BY StoreKey, ProductKey) SELECT s.StoreName, p.ProductName, i.OnHandQuantity FROM internal.retail.FactInventory AS i JOIN latest AS l ON i.StoreKey = l.StoreKey AND i.ProductKey = l.ProductKey AND i.DateKey = l.max_date JOIN internal.retail.DimStore AS s ON i.StoreKey = s.StoreKey JOIN internal.retail.DimProduct AS p ON i.ProductKey = p.ProductKey

### Example 22

Question:
Rank the top 5 customers by total spend in each country

SQL:
WITH customer_sales AS (SELECT c.CustomerKey, c.FirstName, c.LastName, g.RegionCountryName, SUM(s.SalesAmount) AS total_spent, ROW_NUMBER() OVER (PARTITION BY g.RegionCountryName ORDER BY SUM(s.SalesAmount) DESC) AS rn FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimCustomer AS c ON s.CustomerKey = c.CustomerKey JOIN internal.retail.DimGeography AS g ON c.GeographyKey = g.GeographyKey GROUP BY c.CustomerKey, c.FirstName, c.LastName, g.RegionCountryName) SELECT * FROM customer_sales WHERE rn <= 5

### Example 23

Question:
Show cumulative monthly sales for 2009

SQL:
SELECT MONTH(DateKey) AS month, SUM(SalesAmount) AS monthly_sales, SUM(SUM(SalesAmount)) OVER (ORDER BY CASE WHEN MONTH(DateKey) IS NULL THEN 1 ELSE 0 END, MONTH(DateKey)) AS cumulative_sales FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009 GROUP BY month ORDER BY CASE WHEN month IS NULL THEN 1 ELSE 0 END, month

### Example 24

Question:
What is the return rate by product category?

SQL:
SELECT pc.ProductCategoryName, SUM(s.ReturnQuantity) AS total_returns, SUM(s.SalesQuantity) AS total_sales, ROUND(SUM(s.ReturnQuantity) * 100.0 / NULLIF(SUM(s.SalesQuantity), 0), 2) AS return_rate_pct FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimProduct AS p ON s.ProductKey = p.ProductKey JOIN internal.retail.DimProductSubcategory AS ps ON p.ProductSubcategoryKey = ps.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON ps.ProductCategoryKey = pc.ProductCategoryKey GROUP BY pc.ProductCategoryName

### Example 25

Question:
Which season has the highest average daily sales in North America?

SQL:
WITH daily AS (
  SELECT d.DateKey, d.NorthAmericaSeason AS season, sum(f.SalesAmount) AS day_sales
  FROM internal.retail.FactOnlineSales AS f
  JOIN internal.retail.DimDate AS d ON d.DateKey = f.DateKey
  JOIN internal.retail.DimCustomer AS c ON c.CustomerKey = f.CustomerKey
  JOIN internal.retail.DimGeography AS g ON g.GeographyKey = c.GeographyKey
  WHERE g.ContinentName = 'North America'
  GROUP BY d.DateKey, d.NorthAmericaSeason
)
SELECT season AS NorthAmericaSeason, round(avg(day_sales), 2) AS avg_daily_sales
FROM daily
GROUP BY season
ORDER BY avg_daily_sales DESC
LIMIT 1

### Example 26

Question:
How many customers made their first purchase in each quarter of 2007?

SQL:
WITH quarters AS (
  SELECT DISTINCT QUARTER(DateKey) AS quarter
  FROM internal.retail.DimDate
  WHERE CalendarYear = 2007
), first_purchase AS (
  SELECT CustomerKey, min(DateKey) AS first_date
  FROM internal.retail.FactOnlineSales
  GROUP BY CustomerKey
), counts AS (
  SELECT QUARTER(first_date) AS quarter, COUNT(*) AS new_customers
  FROM first_purchase
  WHERE YEAR(first_date) = 2007
  GROUP BY quarter
)
SELECT q.quarter AS quarter, coalesce(c.new_customers, 0) AS new_customers
FROM quarters AS q
LEFT JOIN counts AS c ON q.quarter = c.quarter
ORDER BY q.quarter

### Example 27

Question:
What are the top 10 products by profit margin percentage?

SQL:
SELECT ProductName, UnitPrice, UnitCost, (UnitPrice - UnitCost) * 100.0 / NULLIF(UnitPrice, 0) AS margin_pct FROM internal.retail.DimProduct WHERE UnitPrice > 0 ORDER BY margin_pct DESC, ProductName, ProductKey LIMIT 10

### Example 28

Question:
Compare average sales amount per day between Store and Online channels

SQL:
SELECT CASE WHEN channelKey = 1 THEN 'Store' ELSE 'Online' END AS channel, AVG(daily_sales) AS avg_daily_sales FROM (SELECT channelKey, DateKey, SUM(SalesAmount) AS daily_sales FROM internal.retail.FactSales WHERE channelKey IN (1, 2) GROUP BY channelKey, DateKey) AS _doris_subquery GROUP BY channelKey ORDER BY CASE WHEN channel IS NULL THEN 1 ELSE 0 END, channel

### Example 29

Question:
By what percentage are average daily sales higher or lower on holidays than on regular days?

SQL:
WITH daily_sales AS (SELECT d.DateKey, d.IsHoliday, SUM(s.SalesAmount) AS sales FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimDate AS d ON s.DateKey = d.DateKey GROUP BY d.DateKey, d.IsHoliday), avgs AS (SELECT IsHoliday, AVG(sales) AS avg_sales FROM daily_sales GROUP BY IsHoliday) SELECT ROUND((h.avg_sales - r.avg_sales) * 100.0 / r.avg_sales, 2) AS pct_difference FROM avgs AS h CROSS JOIN avgs AS r WHERE h.IsHoliday = 'Yes' AND r.IsHoliday = 'No'

### Example 30

Question:
Calculate a 7-day moving average of daily online sales for December 2009

SQL:
WITH corrected AS (WITH daily AS (SELECT CAST(DateKey AS DATE) AS sale_date, SUM(SalesAmount) AS daily_sales FROM internal.retail.FactOnlineSales WHERE CAST(DateKey AS DATE) BETWEEN CAST('2009-11-24' AS DATE) AND CAST('2009-12-31' AS DATE) GROUP BY sale_date), win AS (SELECT sale_date, daily_sales, AVG(daily_sales) OVER (ORDER BY sale_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS ma7, COUNT() OVER (ORDER BY sale_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS window_days FROM daily) SELECT sale_date, ROUND(daily_sales, 2) AS daily_sales, ROUND(ma7, 2) AS sales_ma7, CAST(window_days AS INT) AS days_in_window FROM win WHERE sale_date >= CAST('2009-12-01' AS DATE) ORDER BY CASE WHEN sale_date IS NULL THEN 1 ELSE 0 END, sale_date) SELECT sale_date AS DateKey, daily_sales, sales_ma7 AS moving_avg_7d FROM corrected ORDER BY CASE WHEN sale_date IS NULL THEN 1 ELSE 0 END, sale_date

### Example 31

Question:
Compare actual sales revenue to budget for each product category in 2009

SQL:
SELECT pc.ProductCategoryName, SUM(CASE WHEN sp.ScenarioKey = 1 THEN sp.Amount ELSE 0 END) AS actual, SUM(CASE WHEN sp.ScenarioKey = 2 THEN sp.Amount ELSE 0 END) AS budget FROM internal.retail.FactStrategyPlan AS sp JOIN internal.retail.DimProductCategory AS pc ON sp.ProductCategoryKey = pc.ProductCategoryKey JOIN internal.retail.DimAccount AS a ON sp.AccountKey = a.AccountKey WHERE a.AccountName = 'Sale Revenue' AND YEAR(sp.DateKey) = 2009 GROUP BY pc.ProductCategoryName

### Example 32

Question:
What is the total lifetime value for customers who made purchases in all 3 years?

SQL:
SELECT COUNT() AS customer_count, SUM(total_ltv) AS total_ltv FROM (SELECT CustomerKey, SUM(SalesAmount) AS total_ltv FROM internal.retail.FactOnlineSales GROUP BY CustomerKey HAVING COUNT(DISTINCT YEAR(DateKey)) = 3) AS _doris_subquery

### Example 33

Question:
Which 20 product pairs occur together in the most distinct online orders?

SQL:
WITH order_products AS (
  SELECT SalesOrderNumber, ProductKey FROM internal.retail.FactOnlineSales
  GROUP BY SalesOrderNumber, ProductKey
), top_pairs AS (
  SELECT a.ProductKey AS k1, b.ProductKey AS k2, COUNT(*) AS times_together
  FROM order_products a JOIN order_products b
    ON a.SalesOrderNumber=b.SalesOrderNumber AND a.ProductKey<b.ProductKey
  GROUP BY a.ProductKey, b.ProductKey
  ORDER BY times_together DESC, k1, k2 LIMIT 20
)
SELECT p1.ProductName AS product1, p2.ProductName AS product2,t.times_together
FROM top_pairs t JOIN internal.retail.DimProduct p1 ON p1.ProductKey=t.k1
JOIN internal.retail.DimProduct p2 ON p2.ProductKey=t.k2
ORDER BY t.times_together DESC,t.k1,t.k2

### Example 34

Question:
Calculate inventory turnover ratio by product for 2009

SQL:
WITH cogs AS (SELECT ProductKey, SUM(TotalCost) AS total_cogs FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009 GROUP BY ProductKey), avg_inv AS (SELECT ProductKey, AVG(OnHandQuantity * UnitCost) AS avg_inventory FROM internal.retail.FactInventory WHERE YEAR(DateKey) = 2009 GROUP BY ProductKey) SELECT p.ProductName, c.total_cogs, a.avg_inventory, ROUND(c.total_cogs / NULLIF(a.avg_inventory, 0), 2) AS turnover_ratio FROM cogs AS c JOIN avg_inv AS a ON c.ProductKey = a.ProductKey JOIN internal.retail.DimProduct AS p ON c.ProductKey = p.ProductKey ORDER BY turnover_ratio DESC

### Example 35

Question:
List all employees and their manager's name

SQL:
SELECT e.FirstName, e.LastName, e.Title, m.FirstName AS manager_first, m.LastName AS manager_last FROM internal.retail.DimEmployee AS e LEFT JOIN internal.retail.DimEmployee AS m ON e.ParentEmployeeKey = m.EmployeeKey

### Example 36

Question:
Classify customers into Active, At Risk, and Churned based on recency, and report how many customers are in each segment.

SQL:
WITH max_date AS (SELECT MAX(DateKey) AS data_end FROM internal.retail.FactOnlineSales), customer_last AS (SELECT CustomerKey, MAX(DateKey) AS last_purchase FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) SELECT CASE WHEN TIMESTAMPDIFF(MONTH, cl.last_purchase, md.data_end) <= 6 THEN 'Active' WHEN TIMESTAMPDIFF(MONTH, cl.last_purchase, md.data_end) <= 12 THEN 'At Risk' ELSE 'Churned' END AS segment, COUNT() AS customers FROM customer_last AS cl CROSS JOIN max_date AS md GROUP BY segment

### Example 37

Question:
Show each store's total sales and its percentile rank

SQL:
SELECT s.StoreName, SUM(f.SalesAmount) AS total_sales, ROUND(PERCENT_RANK() OVER (ORDER BY CASE WHEN SUM(f.SalesAmount) IS NULL THEN 1 ELSE 0 END, SUM(f.SalesAmount)) * 100, 2) AS percentile FROM internal.retail.FactSales AS f JOIN internal.retail.DimStore AS s ON f.StoreKey = s.StoreKey GROUP BY s.StoreKey, s.StoreName ORDER BY total_sales DESC

### Example 38

Question:
How accurate were the sales forecasts compared to actuals for Q4 2009?

SQL:
WITH actuals AS (SELECT ProductCategoryKey, SUM(Amount) AS actual FROM internal.retail.FactStrategyPlan WHERE ScenarioKey = 1 AND DateKey >= '2009-10-01' AND DateKey <= '2009-12-31' AND AccountKey = 4 GROUP BY ProductCategoryKey), forecasts AS (SELECT ProductCategoryKey, SUM(Amount) AS forecast FROM internal.retail.FactStrategyPlan WHERE ScenarioKey = 3 AND DateKey >= '2009-10-01' AND DateKey <= '2009-12-31' AND AccountKey = 4 GROUP BY ProductCategoryKey) SELECT pc.ProductCategoryName, a.actual, f.forecast, ROUND(ABS(a.actual - f.forecast) * 100.0 / NULLIF(a.actual, 0), 2) AS error_pct FROM actuals AS a JOIN forecasts AS f ON a.ProductCategoryKey = f.ProductCategoryKey JOIN internal.retail.DimProductCategory AS pc ON a.ProductCategoryKey = pc.ProductCategoryKey

### Example 39

Question:
Analyze if new product introductions after June 1, 2007 (excluding June 1) affected existing product sales by subcategory.

SQL:
/* Identify the first product introduction strictly after June 1, 2007 and compare existing-product sales before and after it */ WITH new_products AS (SELECT ProductSubcategoryKey, MIN(CAST(AvailableForSaleDate AS DATE)) AS first_new FROM internal.retail.DimProduct WHERE NOT AvailableForSaleDate IS NULL AND CAST(AvailableForSaleDate AS DATE) > '2007-06-01' GROUP BY ProductSubcategoryKey), existing_sales AS (SELECT p.ProductSubcategoryKey AS ProductSubcategoryKey, CASE WHEN s.DateKey < np.first_new THEN 'before' ELSE 'after' END AS period, SUM(s.SalesAmount) AS sales FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimProduct AS p ON s.ProductKey = p.ProductKey JOIN new_products AS np ON p.ProductSubcategoryKey = np.ProductSubcategoryKey WHERE CAST(p.AvailableForSaleDate AS DATE) < np.first_new GROUP BY p.ProductSubcategoryKey, period) SELECT ps.ProductSubcategoryName, SUM(CASE WHEN period = 'before' THEN sales END) AS before_sales, SUM(CASE WHEN period = 'after' THEN sales END) AS after_sales FROM existing_sales AS es JOIN internal.retail.DimProductSubcategory AS ps ON es.ProductSubcategoryKey = ps.ProductSubcategoryKey GROUP BY ps.ProductSubcategoryName

### Example 40

Question:
What would online sales have been in EUR using end-of-day exchange rates?

SQL:
/* Convert each source currency to USD, then USD to EUR, using the latest rates on or before each sale date */ WITH sales AS (SELECT DateKey, CurrencyKey, SUM(SalesAmount) AS sales_source FROM internal.retail.FactOnlineSales GROUP BY DateKey, CurrencyKey), source_as_of AS (SELECT s.DateKey, s.CurrencyKey, s.sales_source, MAX(r.DateKey) AS source_rate_date, MAX_BY(r.EndOfDayRate, r.DateKey) AS source_rate FROM sales AS s CROSS JOIN internal.retail.FactExchangeRate AS r WHERE r.CurrencyKey = s.CurrencyKey AND r.DateKey <= s.DateKey GROUP BY s.DateKey, s.CurrencyKey, s.sales_source), converted AS (SELECT s.DateKey, s.CurrencyKey, s.sales_source, s.source_rate, MAX(e.DateKey) AS eur_rate_date, MAX_BY(e.EndOfDayRate, e.DateKey) AS eur_rate FROM source_as_of AS s CROSS JOIN internal.retail.FactExchangeRate AS e WHERE e.CurrencyKey = (SELECT CurrencyKey FROM internal.retail.DimCurrency WHERE CurrencyName = 'EUR') AND e.DateKey <= s.DateKey GROUP BY s.DateKey, s.CurrencyKey, s.sales_source, s.source_rate) SELECT SUM(sales_source / NULLIF(source_rate, 0) * eur_rate) AS sales_eur FROM converted

### Example 41

Question:
What were last quarter's sales?

SQL:
/* Ambiguous: assuming last quarter of available data (Q4 2009) */ SELECT SUM(SalesAmount) FROM internal.retail.FactOnlineSales WHERE DateKey >= '2009-10-01' AND DateKey <= '2009-12-31'

### Example 42

Question:
How is the Cameras category performing?

SQL:
WITH annual AS (
  SELECT YEAR(s.DateKey) AS yr, SUM(s.SalesAmount) AS sales
  FROM internal.retail.FactOnlineSales s JOIN internal.retail.DimProduct p ON s.ProductKey=p.ProductKey
  JOIN internal.retail.DimProductSubcategory ps ON ps.ProductSubcategoryKey=p.ProductSubcategoryKey
  JOIN internal.retail.DimProductCategory pc ON pc.ProductCategoryKey=ps.ProductCategoryKey
  WHERE pc.ProductCategoryName='Cameras and camcorders' GROUP BY YEAR(s.DateKey)
)
SELECT yr AS year, sales, sales-COALESCE(LAG(sales) OVER(ORDER BY yr),0) AS yoy_change
FROM annual ORDER BY yr

### Example 43

Question:
Show me the gross margin by region

SQL:
/* Interpreting gross margin as (SalesAmount - TotalCost), region as continent */ SELECT g.ContinentName AS region, SUM(s.SalesAmount) - SUM(s.TotalCost) AS gross_margin FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimCustomer AS c ON s.CustomerKey = c.CustomerKey JOIN internal.retail.DimGeography AS g ON c.GeographyKey = g.GeographyKey GROUP BY g.ContinentName

### Example 44

Question:
Are online sales growing?

SQL:
/* Interpreting as year-over-year growth */ SELECT YEAR(DateKey) AS year, SUM(SalesAmount) AS sales, ROUND((SUM(SalesAmount) - LAG(SUM(SalesAmount), 1, NULL) OVER (ORDER BY CASE WHEN YEAR(DateKey) IS NULL THEN 1 ELSE 0 END, YEAR(DateKey))) * 100.0 / LAG(SUM(SalesAmount), 1, NULL) OVER (ORDER BY CASE WHEN YEAR(DateKey) IS NULL THEN 1 ELSE 0 END, YEAR(DateKey)), 2) AS growth_pct FROM internal.retail.FactOnlineSales GROUP BY year ORDER BY CASE WHEN year IS NULL THEN 1 ELSE 0 END, year

### Example 45

Question:
Which stores have the best sales per square foot?

SQL:
SELECT s.StoreName, SUM(f.SalesAmount) AS total_sales, s.SellingAreaSize, ROUND(SUM(f.SalesAmount) / NULLIF(s.SellingAreaSize, 0), 2) AS sales_per_sqft FROM internal.retail.FactSales AS f JOIN internal.retail.DimStore AS s ON f.StoreKey = s.StoreKey WHERE NOT s.SellingAreaSize IS NULL AND s.SellingAreaSize > 0 GROUP BY s.StoreKey, s.StoreName, s.SellingAreaSize ORDER BY sales_per_sqft DESC LIMIT 10

### Example 46

Question:
What's our most profitable customer segment, defined by education level?

SQL:
/* Interpreting segment as education level, profitable as total profit */ SELECT c.Education AS segment, SUM(s.SalesAmount - s.TotalCost) AS profit FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimCustomer AS c ON s.CustomerKey = c.CustomerKey WHERE NOT c.Education IS NULL GROUP BY c.Education ORDER BY profit DESC LIMIT 1

### Example 47

Question:
What's the average machine downtime per store?

SQL:
SELECT s.StoreName, AVG(i.DownTime) AS avg_downtime_minutes FROM internal.retail.FactITSLA AS i JOIN internal.retail.DimStore AS s ON i.StoreKey = s.StoreKey WHERE NOT i.DownTime IS NULL GROUP BY s.StoreKey, s.StoreName ORDER BY avg_downtime_minutes DESC

### Example 48

Question:
Is there a correlation between IT outages and sales amount?

SQL:
/* Complex: comparing stores with high outages vs low outages */ WITH store_outages AS (SELECT StoreKey, COUNT() AS outage_count, SUM(DownTime) AS total_downtime FROM internal.retail.FactITSLA GROUP BY StoreKey), store_sales AS (SELECT StoreKey, SUM(SalesAmount) AS total_sales FROM internal.retail.FactSales GROUP BY StoreKey) SELECT CASE WHEN so.total_downtime > 1000 THEN 'High Downtime' ELSE 'Low Downtime' END AS downtime_group, AVG(ss.total_sales) AS avg_sales, COUNT() AS store_count FROM store_outages AS so JOIN store_sales AS ss ON so.StoreKey = ss.StoreKey GROUP BY downtime_group

### Example 49

Question:
Roll up all actual Sale Revenue to the root Group entities in the organization hierarchy

SQL:
WITH entity_tree AS (
  SELECT e.EntityKey, e.EntityName, e.ParentEntityKey,
    CASE WHEN e.EntityKey = e.ParentEntityKey THEN e.EntityKey
         WHEN p1.EntityKey = p1.ParentEntityKey THEN p1.EntityKey
         WHEN p2.EntityKey = p2.ParentEntityKey THEN p2.EntityKey
         WHEN p3.EntityKey = p3.ParentEntityKey THEN p3.EntityKey END AS root_key,
    CASE WHEN e.EntityKey = e.ParentEntityKey THEN e.EntityName
         WHEN p1.EntityKey = p1.ParentEntityKey THEN p1.EntityName
         WHEN p2.EntityKey = p2.ParentEntityKey THEN p2.EntityName
         WHEN p3.EntityKey = p3.ParentEntityKey THEN p3.EntityName END AS root_name
  FROM internal.retail.DimEntity e
  LEFT JOIN internal.retail.DimEntity p1 ON e.ParentEntityKey = p1.EntityKey
  LEFT JOIN internal.retail.DimEntity p2 ON p1.ParentEntityKey = p2.EntityKey
  LEFT JOIN internal.retail.DimEntity p3 ON p2.ParentEntityKey = p3.EntityKey
)
SELECT et.root_key, et.root_name, SUM(sp.Amount) AS total_amount
FROM internal.retail.FactStrategyPlan sp
JOIN entity_tree et ON sp.EntityKey = et.EntityKey
WHERE sp.ScenarioKey = 1 AND sp.AccountKey = 4
GROUP BY et.root_key, et.root_name
ORDER BY et.root_key

### Example 50

Question:
What's the same-store sales growth comparing 2009 to 2008?

SQL:
WITH stores_both_years AS (SELECT DISTINCT StoreKey FROM internal.retail.FactSales WHERE YEAR(DateKey) = 2008 INTERSECT DISTINCT SELECT DISTINCT StoreKey FROM internal.retail.FactSales WHERE YEAR(DateKey) = 2009), sales_2008 AS (SELECT SUM(SalesAmount) AS sales FROM internal.retail.FactSales WHERE YEAR(DateKey) = 2008 AND StoreKey IN (SELECT StoreKey FROM stores_both_years)), sales_2009 AS (SELECT SUM(SalesAmount) AS sales FROM internal.retail.FactSales WHERE YEAR(DateKey) = 2009 AND StoreKey IN (SELECT StoreKey FROM stores_both_years)) SELECT s9.sales AS sales_2009, s8.sales AS sales_2008, ROUND((s9.sales - s8.sales) * 100.0 / s8.sales, 2) AS growth_pct FROM sales_2009 AS s9 CROSS JOIN sales_2008 AS s8

### Example 51

Question:
How many stores are there in total?

SQL:
SELECT COUNT(*) AS total_stores FROM internal.retail.DimStore

### Example 52

Question:
What is the highest unit price in the product catalog?

SQL:
SELECT MAX(UnitPrice) AS max_unit_price FROM internal.retail.DimProduct

### Example 53

Question:
How many online orders were placed in 2009?

SQL:
SELECT COUNT(DISTINCT SalesOrderNumber) AS total_orders FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009

### Example 54

Question:
What is the total return amount from online sales?

SQL:
SELECT SUM(ReturnAmount) AS total_return_amount FROM internal.retail.FactOnlineSales

### Example 55

Question:
How many female customers are in the database?

SQL:
SELECT COUNT(*) AS female_customers FROM internal.retail.DimCustomer WHERE Gender = 'F'

### Example 56

Question:
What is the average yearly income of our customers?

SQL:
SELECT AVG(YearlyIncome) AS avg_yearly_income FROM internal.retail.DimCustomer

### Example 57

Question:
How many distinct product brands do we carry?

SQL:
SELECT COUNT(DISTINCT BrandName) AS total_brands FROM internal.retail.DimProduct

### Example 58

Question:
What was the largest sales amount on a single online order line?

SQL:
SELECT MAX(SalesAmount) AS max_line_sales_amount FROM internal.retail.FactOnlineSales

### Example 59

Question:
How many holidays are on the calendar?

SQL:
SELECT COUNT(*) AS holiday_days FROM internal.retail.DimDate WHERE IsHoliday = 'Yes'

### Example 60

Question:
How many employees work in the Production department?

SQL:
SELECT COUNT(*) AS production_employees FROM internal.retail.DimEmployee WHERE DepartmentName = 'Production'

### Example 61

Question:
Which product subcategories generated more than $1 million in online sales in 2009?

SQL:
SELECT psc.ProductSubcategoryName, SUM(f.SalesAmount) AS total_sales FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON f.ProductKey = p.ProductKey JOIN internal.retail.DimProductSubcategory AS psc ON p.ProductSubcategoryKey = psc.ProductSubcategoryKey WHERE YEAR(f.DateKey) = 2009 GROUP BY psc.ProductSubcategoryName HAVING total_sales > 1000000 ORDER BY total_sales DESC

### Example 62

Question:
For each product brand, show total online revenue and units sold in 2008, listing only brands with at least 500 units.

SQL:
SELECT p.BrandName, SUM(f.SalesAmount) AS revenue, SUM(f.SalesQuantity) AS units FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON f.ProductKey = p.ProductKey WHERE YEAR(f.DateKey) = 2008 GROUP BY p.BrandName HAVING units >= 500 ORDER BY revenue DESC

### Example 63

Question:
What is the average online order value by customer occupation?

SQL:
SELECT c.Occupation, SUM(f.SalesAmount) / NULLIF(COUNT(DISTINCT f.SalesOrderNumber), 0) AS avg_order_value, COUNT(DISTINCT f.SalesOrderNumber) AS orders FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimCustomer AS c ON f.CustomerKey = c.CustomerKey GROUP BY c.Occupation ORDER BY avg_order_value DESC

### Example 64

Question:
Show monthly online gross margin dollars and margin percent for 2009.

SQL:
SELECT MONTH(DateKey) AS month, SUM(SalesAmount) - SUM(TotalCost) AS gross_margin, (SUM(SalesAmount) - SUM(TotalCost)) * 100.0 / NULLIF(SUM(SalesAmount), 0) AS margin_pct FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009 GROUP BY month ORDER BY CASE WHEN month IS NULL THEN 1 ELSE 0 END, month

### Example 65

Question:
Which store managers run stores with more than $5M in total all-channel sales?

SQL:
SELECT DISTINCT StoreManager
FROM (
  SELECT s.StoreManager, s.StoreKey
  FROM internal.retail.FactSales f
  JOIN internal.retail.DimStore s ON f.StoreKey = s.StoreKey
  GROUP BY s.StoreManager, s.StoreKey
  HAVING SUM(f.SalesAmount) > 5000000
) t

### Example 66

Question:
What's the total discount amount given in each quarter of 2009 (excluding no-discount transactions)?

SQL:
SELECT QUARTER(DateKey) AS quarter, SUM(DiscountAmount) AS total_discount, COUNT(DISTINCT SalesOrderNumber) AS discounted_orders FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009 AND PromotionKey <> 1 GROUP BY quarter ORDER BY CASE WHEN quarter IS NULL THEN 1 ELSE 0 END, quarter

### Example 67

Question:
Which product colors have the highest average online unit price realized, among colors with at least 1000 units sold?

SQL:
SELECT p.ColorName, SUM(f.SalesAmount) / NULLIF(SUM(f.SalesQuantity), 0) AS avg_realized_price, SUM(f.SalesQuantity) AS units FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON f.ProductKey = p.ProductKey GROUP BY p.ColorName HAVING units >= 1000 ORDER BY avg_realized_price DESC

### Example 68

Question:
How many online orders were placed on holidays vs non-holidays in 2009, and the revenue for each?

SQL:
SELECT d.IsHoliday, COUNT(DISTINCT f.SalesOrderNumber) AS orders, SUM(f.SalesAmount) AS revenue FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimDate AS d ON f.DateKey = d.DateKey WHERE YEAR(f.DateKey) = 2009 GROUP BY d.IsHoliday

### Example 69

Question:
Which promotion categories drove the most discounted online revenue, and what average discount percent did they achieve?

SQL:
SELECT pr.PromotionCategory, SUM(f.SalesAmount) AS revenue, SUM(f.DiscountAmount) AS total_discount, SUM(f.DiscountAmount) * 100.0 / NULLIF(SUM(f.SalesAmount + f.DiscountAmount), 0) AS avg_discount_pct FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimPromotion AS pr ON f.PromotionKey = pr.PromotionKey WHERE f.PromotionKey <> 1 GROUP BY pr.PromotionCategory ORDER BY revenue DESC

### Example 70

Question:
For each store type, what are the total all-channel sales and average selling area size?

SQL:
SELECT s.StoreType, SUM(f.store_revenue) AS revenue, AVG(s.SellingAreaSize) AS avg_area FROM (SELECT StoreKey, SUM(SalesAmount) AS store_revenue FROM internal.retail.FactSales GROUP BY StoreKey) AS f JOIN internal.retail.DimStore AS s ON f.StoreKey = s.StoreKey GROUP BY s.StoreType ORDER BY revenue DESC

### Example 71

Question:
For each product category, which subcategory had the highest online sales in 2009, and what was that amount?

SQL:
WITH ranked AS (SELECT pc.ProductCategoryName AS category, psc.ProductSubcategoryName AS subcategory, SUM(f.SalesAmount) AS sales, ROW_NUMBER() OVER (PARTITION BY pc.ProductCategoryName ORDER BY SUM(f.SalesAmount) DESC) AS rn FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON f.ProductKey = p.ProductKey JOIN internal.retail.DimProductSubcategory AS psc ON p.ProductSubcategoryKey = psc.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON psc.ProductCategoryKey = pc.ProductCategoryKey WHERE YEAR(f.DateKey) = 2009 GROUP BY pc.ProductCategoryName, psc.ProductSubcategoryName) SELECT category, subcategory, ROUND(sales, 2) AS sales_amount FROM ranked WHERE rn = 1 ORDER BY sales_amount DESC

### Example 72

Question:
Show the running cumulative total of online sales by quarter across 2007-2009.

SQL:
SELECT YEAR(DateKey) AS year, QUARTER(DateKey) AS quarter, ROUND(SUM(SalesAmount), 2) AS quarterly_sales, ROUND(SUM(SUM(SalesAmount)) OVER (ORDER BY YEAR(DateKey), QUARTER(DateKey) ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS cumulative_sales FROM internal.retail.FactOnlineSales GROUP BY year, quarter ORDER BY CASE WHEN year IS NULL THEN 1 ELSE 0 END, year, CASE WHEN quarter IS NULL THEN 1 ELSE 0 END, quarter

### Example 73

Question:
Which 10 products have the largest gap between their current on-hand inventory and safety stock level?

SQL:
WITH latest AS (SELECT StoreKey, ProductKey, MAX(DateKey) AS max_date FROM internal.retail.FactInventory GROUP BY StoreKey, ProductKey) SELECT p.ProductName, SUM(i.OnHandQuantity) AS total_on_hand, SUM(i.SafetyStockQuantity) AS total_safety, SUM(i.OnHandQuantity) - SUM(i.SafetyStockQuantity) AS gap FROM internal.retail.FactInventory AS i JOIN latest AS l ON i.StoreKey = l.StoreKey AND i.ProductKey = l.ProductKey AND i.DateKey = l.max_date JOIN internal.retail.DimProduct AS p ON i.ProductKey = p.ProductKey GROUP BY p.ProductName ORDER BY gap DESC LIMIT 10

### Example 74

Question:
For each store, rank the top 3 products by sales in 2009 and show each product's share of the store's total.

SQL:
WITH prod_store AS (
  SELECT f.StoreKey, f.ProductKey, sum(f.SalesAmount) AS sales
  FROM internal.retail.FactSales f
  WHERE YEAR(f.DateKey) = 2009
  GROUP BY f.StoreKey, f.ProductKey
),
ranked AS (
  SELECT StoreKey, ProductKey, sales,
         row_number() OVER (PARTITION BY StoreKey ORDER BY sales DESC, ProductKey) AS rn,
         sum(sales) OVER (PARTITION BY StoreKey) AS store_total
  FROM prod_store
)
SELECT s.StoreName, p.ProductName, round(r.sales, 2) AS product_sales,
       round(r.sales * 100.0 / nullif(r.store_total, 0), 2) AS pct_of_store
FROM ranked r
JOIN internal.retail.DimStore s ON r.StoreKey = s.StoreKey
JOIN internal.retail.DimProduct p ON r.ProductKey = p.ProductKey
WHERE r.rn <= 3
ORDER BY s.StoreName, r.rn

### Example 75

Question:
Which customers increased their spending by more than 50% from 2008 to 2009?

SQL:
WITH yearly AS (SELECT CustomerKey, SUM(CASE WHEN YEAR(DateKey) = 2008 THEN SalesAmount ELSE 0 END) AS y2008, SUM(CASE WHEN YEAR(DateKey) = 2009 THEN SalesAmount ELSE 0 END) AS y2009 FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) SELECT c.FirstName, c.LastName, ROUND(y.y2008, 2) AS spend_2008, ROUND(y.y2009, 2) AS spend_2009, ROUND((y.y2009 - y.y2008) * 100.0 / NULLIF(y.y2008, 0), 2) AS pct_growth FROM yearly AS y JOIN internal.retail.DimCustomer AS c ON y.CustomerKey = c.CustomerKey WHERE y.y2008 > 0 AND (y.y2009 - y.y2008) / NULLIF(y.y2008, 0) > 0.5 ORDER BY pct_growth DESC

### Example 76

Question:
For each product category, what percentage of total online sales came from repeat customers (customers with 2+ orders)?

SQL:
WITH cust_orders AS (SELECT CustomerKey, COUNT(DISTINCT SalesOrderNumber) AS n_orders FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) SELECT pc.ProductCategoryName AS category, ROUND(SUM(CASE WHEN co.n_orders >= 2 THEN f.SalesAmount ELSE 0 END) * 100.0 / NULLIF(SUM(f.SalesAmount), 0), 2) AS pct_repeat_customer_sales FROM internal.retail.FactOnlineSales AS f JOIN cust_orders AS co ON f.CustomerKey = co.CustomerKey JOIN internal.retail.DimProduct AS p ON f.ProductKey = p.ProductKey JOIN internal.retail.DimProductSubcategory AS psc ON p.ProductSubcategoryKey = psc.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON psc.ProductCategoryKey = pc.ProductCategoryKey GROUP BY category ORDER BY pct_repeat_customer_sales DESC

### Example 77

Question:
For each month in 2009, what is the month-over-month growth rate of online sales?

SQL:
WITH monthly AS (
  SELECT DATE_TRUNC(DateKey,'month') AS month_start, sum(SalesAmount) AS sales_amount
  FROM internal.retail.FactOnlineSales
  WHERE DateKey >= '2008-12-01' AND DateKey < '2010-01-01'
  GROUP BY month_start
), with_prior AS (
  SELECT month_start, sales_amount,
         LAG(sales_amount,1,NULL) OVER (ORDER BY month_start) AS prior_sales
  FROM monthly
)
SELECT MONTH(month_start) AS month, round(sales_amount, 2) AS sales,
       round(prior_sales, 2) AS prev_month_sales,
       round((sales_amount - prior_sales) * 100.0 / nullIf(prior_sales, 0), 2) AS mom_growth_pct
FROM with_prior
WHERE month_start >= '2009-01-01'
ORDER BY month_start

### Example 78

Question:
Rank promotion categories by total discount amount given in 2009, and show each one's share of all discounts.

SQL:
WITH promo AS (SELECT pr.PromotionCategory AS category, SUM(f.DiscountAmount) AS disc FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimPromotion AS pr ON f.PromotionKey = pr.PromotionKey WHERE f.PromotionKey <> 1 AND YEAR(f.DateKey) = 2009 GROUP BY category) SELECT category, ROUND(disc, 2) AS discount_total, RANK() OVER (ORDER BY disc DESC) AS rnk, ROUND(disc * 100.0 / NULLIF(SUM(disc) OVER (), 0), 2) AS pct_of_total FROM promo ORDER BY CASE WHEN rnk IS NULL THEN 1 ELSE 0 END, rnk

### Example 79

Question:
Which 10 stores had the highest sales-to-quota attainment in 2009?

SQL:
WITH actuals AS (
  SELECT StoreKey, sum(SalesAmount) AS actual_sales
  FROM internal.retail.FactSales
  WHERE YEAR(DateKey) = 2009
  GROUP BY StoreKey
),
quotas AS (
  SELECT StoreKey, sum(SalesAmountQuota) AS quota
  FROM internal.retail.FactSalesQuota
  WHERE YEAR(DateKey) = 2009 AND ScenarioKey = 2
  GROUP BY StoreKey
)
SELECT s.StoreName,
       a.actual_sales AS actual_sales,
       q.quota AS quota,
       a.actual_sales * 100.0 / nullif(q.quota, 0) AS attainment_pct
FROM actuals a
JOIN quotas q ON a.StoreKey = q.StoreKey
JOIN internal.retail.DimStore s ON a.StoreKey = s.StoreKey
WHERE q.quota > 0
ORDER BY attainment_pct DESC, a.StoreKey
LIMIT 10

### Example 80

Question:
For each country, what is the average days between a customer's first and most recent purchase?

SQL:
WITH cust AS (SELECT CustomerKey, MIN(DateKey) AS first_d, MAX(DateKey) AS last_d FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) SELECT g.RegionCountryName AS country, COUNT(*) AS n_customers, ROUND(AVG(DATEDIFF(cust.last_d, cust.first_d)), 1) AS avg_active_days FROM cust JOIN internal.retail.DimCustomer AS c ON cust.CustomerKey = c.CustomerKey JOIN internal.retail.DimGeography AS g ON c.GeographyKey = g.GeographyKey GROUP BY country ORDER BY avg_active_days DESC

### Example 81

Question:
Compute the average customer lifetime value broken down by the year each customer first made a purchase, and include how many customers fall into each cohort.

SQL:
WITH first_purchase AS (SELECT CustomerKey, YEAR(MIN(DateKey)) AS cohort_year FROM internal.retail.FactOnlineSales GROUP BY CustomerKey), customer_spend AS (SELECT CustomerKey, SUM(SalesAmount) AS lifetime_spend FROM internal.retail.FactOnlineSales GROUP BY CustomerKey), joined AS (SELECT f.cohort_year, c.lifetime_spend FROM first_purchase AS f JOIN customer_spend AS c USING (CustomerKey)) SELECT cohort_year, COUNT() AS customers_in_cohort, ROUND(AVG(lifetime_spend), 2) AS avg_ltv, ROUND(SUM(lifetime_spend), 2) AS total_ltv FROM joined GROUP BY cohort_year ORDER BY CASE WHEN cohort_year IS NULL THEN 1 ELSE 0 END, cohort_year

### Example 82

Question:
For each manager with direct reports, show how many people they manage and the average hire tenure of their team in years.

SQL:
WITH reports AS (SELECT ParentEmployeeKey AS mgr_key, COUNT() AS direct_reports, AVG(DATEDIFF(CAST('2009-12-31' AS DATE), CAST(HireDate AS DATE)) / 365.25) AS avg_tenure_years FROM internal.retail.DimEmployee WHERE NOT ParentEmployeeKey IS NULL AND NOT HireDate IS NULL GROUP BY mgr_key) SELECT CONCAT(CONCAT(m.FirstName, ' '), m.LastName) AS manager_name, m.Title, r.direct_reports, ROUND(r.avg_tenure_years, 2) AS avg_team_tenure_years FROM reports AS r JOIN internal.retail.DimEmployee AS m ON m.EmployeeKey = CAST(r.mgr_key AS INT) ORDER BY r.direct_reports DESC, CASE WHEN manager_name IS NULL THEN 1 ELSE 0 END, manager_name

### Example 83

Question:
Show the year-over-year retention: of customers who first bought in 2007, how many came back in 2008, and of those how many came back again in 2009?

SQL:
WITH first_yr AS (
  SELECT CustomerKey, YEAR(MIN(DateKey)) AS first_year
  FROM internal.retail.FactOnlineSales
  GROUP BY CustomerKey
), cohort_2007 AS (
  SELECT CustomerKey FROM first_yr WHERE first_year = 2007
), active AS (
  SELECT CustomerKey, YEAR(DateKey) AS y
  FROM internal.retail.FactOnlineSales
  WHERE CustomerKey IN (SELECT CustomerKey FROM cohort_2007)
  GROUP BY CustomerKey, y
)
SELECT (SELECT COUNT(*) FROM cohort_2007) AS cohort_size_2007,
       COUNT(DISTINCT IF(y = 2008, CustomerKey, NULL)) AS returned_2008,
       ROUND(COUNT(DISTINCT IF(y = 2008, CustomerKey, NULL)) * 100.0
             / (SELECT COUNT(*) FROM cohort_2007), 2) AS retention_2008_pct,
       COUNT(DISTINCT IF(y = 2008 AND next_customer IS NOT NULL, CustomerKey, NULL)) AS returned_2008_and_2009,
       ROUND(COUNT(DISTINCT IF(y = 2009, CustomerKey, NULL)) * 100.0
             / (SELECT COUNT(*) FROM cohort_2007), 2) AS retention_2009_pct
FROM active a
LEFT JOIN (
  SELECT CustomerKey AS next_customer FROM active WHERE y = 2009
) AS next_year ON a.CustomerKey = next_year.next_customer

### Example 84

Question:
Perform ABC analysis on products for 2009: identify the 'A' products (top 80% of revenue), 'B' (next 15%), and 'C' (remaining 5%), and report how many products fall in each class.

SQL:
WITH prod_rev AS (SELECT ProductKey, SUM(SalesAmount) AS rev FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009 GROUP BY ProductKey), ranked AS (SELECT ProductKey, rev, SUM(rev) OVER (ORDER BY rev DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cum_rev, SUM(rev) OVER () AS total_rev FROM prod_rev), classed AS (SELECT ProductKey, CASE WHEN cum_rev / total_rev <= 0.80 THEN 'A' WHEN cum_rev / total_rev <= 0.95 THEN 'B' ELSE 'C' END AS abc_class, rev FROM ranked) SELECT abc_class, COUNT() AS product_count, ROUND(SUM(rev), 2) AS revenue, ROUND(SUM(rev) * 100.0 / (SELECT SUM(rev) FROM prod_rev), 2) AS pct_of_revenue FROM classed GROUP BY abc_class ORDER BY CASE WHEN abc_class IS NULL THEN 1 ELSE 0 END, abc_class

### Example 85

Question:
Calculate each store's 2009 quota attainment: actual sales divided by sales amount quota, and list the top and bottom 5 performers.

SQL:
WITH quotas AS (SELECT StoreKey, SUM(SalesAmountQuota) AS quota_amt FROM internal.retail.FactSalesQuota WHERE YEAR(DateKey) = 2009 AND ScenarioKey = 2 GROUP BY StoreKey), actuals AS (SELECT StoreKey, SUM(SalesAmount) AS actual_amt FROM internal.retail.FactSales WHERE YEAR(DateKey) = 2009 GROUP BY StoreKey), perf AS (SELECT s.StoreKey AS store_key, s.StoreName, a.actual_amt, q.quota_amt, a.actual_amt * 100.0 / NULLIF(q.quota_amt, 0) AS attainment_pct FROM actuals AS a JOIN quotas AS q USING (StoreKey) JOIN internal.retail.DimStore AS s ON s.StoreKey = a.StoreKey WHERE q.quota_amt > 0) SELECT * FROM ((SELECT 'TOP' AS bucket, store_key, StoreName, actual_amt, quota_amt, attainment_pct FROM perf ORDER BY attainment_pct DESC LIMIT 5) UNION ALL (SELECT 'BOTTOM' AS bucket, store_key, StoreName, actual_amt, quota_amt, attainment_pct FROM perf ORDER BY CASE WHEN attainment_pct IS NULL THEN 1 ELSE 0 END, attainment_pct ASC LIMIT 5)) AS _doris_subquery ORDER BY CASE WHEN bucket IS NULL THEN 1 ELSE 0 END, bucket, attainment_pct DESC

### Example 86

Question:
Analyze the relationship between discount depth and sales volume: for each product subcategory, show the correlation between promotion discount percent and sales quantity in 2009.

SQL:
WITH enriched AS (
  SELECT psc.ProductSubcategoryName,
         p.DiscountPercent,
         fos.SalesQuantity
  FROM internal.retail.FactOnlineSales fos
  JOIN internal.retail.DimPromotion p ON p.PromotionKey = fos.PromotionKey
  JOIN internal.retail.DimProduct dp ON dp.ProductKey = fos.ProductKey
  JOIN internal.retail.DimProductSubcategory psc ON CAST(dp.ProductSubcategoryKey AS INT) = psc.ProductSubcategoryKey
  WHERE YEAR(fos.DateKey) = 2009 AND p.DiscountPercent IS NOT NULL
),
stats AS (
  SELECT ProductSubcategoryName,
         corr(DiscountPercent, SalesQuantity) AS discount_qty_corr,
         COUNT(*) AS observations
  FROM enriched
  GROUP BY ProductSubcategoryName
)
SELECT ProductSubcategoryName,
       round(discount_qty_corr, 3) AS corr_discount_vs_qty,
       observations
FROM stats
ORDER BY discount_qty_corr DESC

### Example 87

Question:
Calculate days-of-inventory-coverage per product: current on-hand quantity divided by average daily sales quantity in the last 90 days of 2009. Show the 20 products with the lowest coverage.

SQL:
WITH online_stores AS (
  SELECT StoreKey
  FROM internal.retail.DimStore
  WHERE StoreType = 'Online'
), latest_stock AS (
  SELECT StoreKey, ProductKey, MAX_BY(OnHandQuantity, DateKey) AS latest_on_hand
  FROM internal.retail.FactInventory
  WHERE StoreKey IN (SELECT StoreKey FROM online_stores)
    AND DateKey <= '2009-12-31'
  GROUP BY StoreKey, ProductKey
), inventory AS (
  SELECT ProductKey, sum(latest_on_hand) AS on_hand
  FROM latest_stock
  GROUP BY ProductKey
  HAVING COUNT(*) = (SELECT COUNT(*) FROM online_stores)
), demand AS (
  SELECT ProductKey, sum(SalesQuantity) AS units_90d
  FROM internal.retail.FactOnlineSales
  WHERE DateKey BETWEEN '2009-10-03' AND '2009-12-31'
    AND StoreKey IN (SELECT StoreKey FROM online_stores)
  GROUP BY ProductKey
  HAVING units_90d > 0
)
SELECT p.ProductName, i.on_hand,
       round(d.units_90d / 90.0, 2) AS avg_daily_qty,
       round(i.on_hand * 90.0 / d.units_90d, 1) AS days_of_coverage
FROM inventory AS i
JOIN demand AS d ON d.ProductKey = i.ProductKey
JOIN internal.retail.DimProduct AS p ON p.ProductKey = i.ProductKey
ORDER BY i.on_hand * 90.0 / d.units_90d ASC, i.ProductKey
LIMIT 20

### Example 88

Question:
Identify loyal customers who made at least one purchase in every quarter of 2009, and show their total spend ranked highest to lowest (top 20).

SQL:
WITH cust_q AS (SELECT CustomerKey, QUARTER(DateKey) AS q FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009 GROUP BY CustomerKey, q), loyal AS (SELECT CustomerKey FROM cust_q GROUP BY CustomerKey HAVING COUNT(DISTINCT q) = 4), spend AS (SELECT CustomerKey, SUM(SalesAmount) AS spend_2009 FROM internal.retail.FactOnlineSales WHERE YEAR(DateKey) = 2009 AND CustomerKey IN (SELECT CustomerKey FROM loyal) GROUP BY CustomerKey) SELECT CONCAT(CONCAT(c.FirstName, ' '), c.LastName) AS customer_name, ROUND(s.spend_2009, 2) AS total_spend_2009 FROM spend AS s JOIN internal.retail.DimCustomer AS c ON c.CustomerKey = s.CustomerKey ORDER BY s.spend_2009 DESC, customer_name LIMIT 20

### Example 89

Question:
For each customer, classify them as Active, At Risk, or Churned based on recency, then compute average spend and product variety (distinct products purchased) per segment.

SQL:
WITH cust_recency AS (SELECT CustomerKey, MAX(DateKey) AS last_purchase, SUM(SalesAmount) AS total_spend, COUNT(DISTINCT ProductKey) AS distinct_products FROM internal.retail.FactOnlineSales GROUP BY CustomerKey), segmented AS (SELECT *, TIMESTAMPDIFF(MONTH, last_purchase, CAST('2009-12-31' AS DATE)) AS months_inactive, CASE WHEN TIMESTAMPDIFF(MONTH, last_purchase, CAST('2009-12-31' AS DATE)) <= 6 THEN 'Active' WHEN TIMESTAMPDIFF(MONTH, last_purchase, CAST('2009-12-31' AS DATE)) <= 12 THEN 'At Risk' ELSE 'Churned' END AS segment FROM cust_recency) SELECT segment, COUNT() AS customers, ROUND(AVG(total_spend), 2) AS avg_spend, ROUND(AVG(distinct_products), 1) AS avg_distinct_products FROM segmented GROUP BY segment ORDER BY CASE WHEN CASE segment WHEN 'Active' THEN 1 WHEN 'At Risk' THEN 2 ELSE 3 END IS NULL THEN 1 ELSE 0 END, CASE segment WHEN 'Active' THEN 1 WHEN 'At Risk' THEN 2 ELSE 3 END

### Example 90

Question:
Compute the gross margin percentage trend by product category across 2007, 2008, and 2009 and show the year-over-year change in margin in percentage points.

SQL:
WITH yearly AS (SELECT pc.ProductCategoryName AS category, YEAR(fos.DateKey) AS y, SUM(fos.SalesAmount) AS rev, SUM(fos.TotalCost) AS cost FROM internal.retail.FactOnlineSales AS fos JOIN internal.retail.DimProduct AS p ON p.ProductKey = fos.ProductKey JOIN internal.retail.DimProductSubcategory AS psc ON CAST(p.ProductSubcategoryKey AS INT) = psc.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON pc.ProductCategoryKey = psc.ProductCategoryKey GROUP BY category, y), margins AS (SELECT category, y, (rev - cost) * 100.0 / NULLIF(rev, 0) AS margin_pct FROM yearly), pivoted AS (SELECT category, ANY_VALUE(CASE WHEN y = 2007 THEN margin_pct ELSE NULL END) AS m_2007, ANY_VALUE(CASE WHEN y = 2008 THEN margin_pct ELSE NULL END) AS m_2008, ANY_VALUE(CASE WHEN y = 2009 THEN margin_pct ELSE NULL END) AS m_2009 FROM margins GROUP BY category) SELECT category, ROUND(m_2007, 2) AS margin_2007_pct, ROUND(m_2008, 2) AS margin_2008_pct, ROUND(m_2009, 2) AS margin_2009_pct, ROUND(m_2008 - m_2007, 2) AS delta_08_07_pp, ROUND(m_2009 - m_2008, 2) AS delta_09_08_pp FROM pivoted ORDER BY m_2009 DESC

### Example 91

Question:
Is there a relationship between a customer's yearly income and how much they spend online?

SQL:
SELECT CORR(c.YearlyIncome, cust_spend.total_spend) AS income_spend_correlation, COUNT() AS customers_analyzed FROM (SELECT CustomerKey, SUM(SalesAmount) AS total_spend FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) AS cust_spend JOIN internal.retail.DimCustomer AS c ON c.CustomerKey = cust_spend.CustomerKey WHERE NOT c.YearlyIncome IS NULL

### Example 92

Question:
Which 10 product brands were our most profitable last quarter?

SQL:
SELECT p.BrandName, SUM(f.SalesAmount) AS revenue, SUM(f.SalesAmount - f.TotalCost) AS gross_margin_dollars, SUM(f.SalesAmount - f.TotalCost) / NULLIF(SUM(f.SalesAmount), 0) * 100 AS gross_margin_pct FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON p.ProductKey = f.ProductKey WHERE f.DateKey BETWEEN CAST('2009-10-01' AS DATE) AND CAST('2009-12-31' AS DATE) AND NOT p.BrandName IS NULL GROUP BY p.BrandName ORDER BY gross_margin_dollars DESC LIMIT 10

### Example 93

Question:
Is there evidence of price elasticity — do bigger discount percentages actually move more units across our promotions?

SQL:
WITH promo_stats AS (SELECT f.PromotionKey, dp.DiscountPercent, SUM(f.SalesQuantity) AS units_sold, SUM(f.SalesAmount) AS revenue FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimPromotion AS dp ON dp.PromotionKey = f.PromotionKey WHERE f.PromotionKey <> 1 AND NOT dp.DiscountPercent IS NULL GROUP BY f.PromotionKey, dp.DiscountPercent) SELECT CORR(DiscountPercent, units_sold) AS discount_qty_correlation, CORR(DiscountPercent, revenue) AS discount_revenue_correlation, COUNT() AS promos_analyzed FROM promo_stats

### Example 94

Question:
Which of our stores look like they're losing momentum going into year-end — sales trending down from Q3 to Q4 2009?

SQL:
SELECT s.StoreName, SUM(CASE WHEN QUARTER(f.DateKey) = 3 THEN f.SalesAmount ELSE 0 END) AS q3_sales, SUM(CASE WHEN QUARTER(f.DateKey) = 4 THEN f.SalesAmount ELSE 0 END) AS q4_sales, (SUM(CASE WHEN QUARTER(f.DateKey) = 4 THEN f.SalesAmount ELSE 0 END) - SUM(CASE WHEN QUARTER(f.DateKey) = 3 THEN f.SalesAmount ELSE 0 END)) * 100.0 / NULLIF(SUM(CASE WHEN QUARTER(f.DateKey) = 3 THEN f.SalesAmount ELSE 0 END), 0) AS qoq_pct_change FROM internal.retail.FactSales AS f JOIN internal.retail.DimStore AS s ON s.StoreKey = f.StoreKey WHERE YEAR(f.DateKey) = 2009 GROUP BY s.StoreKey, s.StoreName HAVING q3_sales > 0 AND qoq_pct_change < 0 ORDER BY CASE WHEN qoq_pct_change IS NULL THEN 1 ELSE 0 END, qoq_pct_change ASC LIMIT 20

### Example 95

Question:
For each product category, how does online revenue from promoted sales compare with full-price revenue? Show both amounts, their ratio and the total discount given.

SQL:
SELECT pc.ProductCategoryName,
       SUM(CASE WHEN f.PromotionKey <> 1 THEN f.SalesAmount ELSE 0 END) AS promo_revenue,
       SUM(CASE WHEN f.PromotionKey = 1 THEN f.SalesAmount ELSE 0 END) AS full_price_revenue,
       SUM(CASE WHEN f.PromotionKey <> 1 THEN f.SalesAmount ELSE 0 END)
         / NULLIF(SUM(CASE WHEN f.PromotionKey = 1 THEN f.SalesAmount ELSE 0 END), 0) AS promo_to_fullprice_ratio,
       SUM(f.DiscountAmount) AS total_discount_given
FROM internal.retail.FactOnlineSales f
JOIN internal.retail.DimProduct p ON f.ProductKey = p.ProductKey
JOIN internal.retail.DimProductSubcategory ps ON ps.ProductSubcategoryKey = p.ProductSubcategoryKey
JOIN internal.retail.DimProductCategory pc ON pc.ProductCategoryKey = ps.ProductCategoryKey
GROUP BY pc.ProductCategoryName
ORDER BY promo_to_fullprice_ratio DESC

### Example 96

Question:
For each yearly customer cohort, what fraction actually came back and bought again in a later year?

SQL:
WITH first_year AS (SELECT CustomerKey, YEAR(MIN(DateKey)) AS first_year FROM internal.retail.FactOnlineSales GROUP BY CustomerKey), years_active AS (SELECT CustomerKey, COUNT(DISTINCT YEAR(DateKey)) AS years_with_activity FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) SELECT fy.first_year AS cohort_year, COUNT() AS cohort_size, COUNT(CASE WHEN ya.years_with_activity > 1 THEN 1 ELSE NULL END) AS returning_customers, COUNT(CASE WHEN ya.years_with_activity > 1 THEN 1 ELSE NULL END) * 100.0 / COUNT() AS retention_pct FROM first_year AS fy JOIN years_active AS ya ON ya.CustomerKey = fy.CustomerKey GROUP BY fy.first_year ORDER BY CASE WHEN cohort_year IS NULL THEN 1 ELSE 0 END, cohort_year

### Example 97

Question:
Which 15 products had the largest percentage increase in online sales from H1 to H2 2009? Include only products with at least $1,000 in H1 sales and higher H2 sales. Rank by percentage increase, highest first.

SQL:
SELECT p.ProductName, SUM(CASE WHEN MONTH(f.DateKey) <= 6 THEN f.SalesAmount ELSE 0 END) AS h1_sales, SUM(CASE WHEN MONTH(f.DateKey) >= 7 THEN f.SalesAmount ELSE 0 END) AS h2_sales, (SUM(CASE WHEN MONTH(f.DateKey) >= 7 THEN f.SalesAmount ELSE 0 END) - SUM(CASE WHEN MONTH(f.DateKey) <= 6 THEN f.SalesAmount ELSE 0 END)) * 100.0 / NULLIF(SUM(CASE WHEN MONTH(f.DateKey) <= 6 THEN f.SalesAmount ELSE 0 END), 0) AS h2_vs_h1_pct FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON p.ProductKey = f.ProductKey WHERE YEAR(f.DateKey) = 2009 GROUP BY p.ProductKey, p.ProductName HAVING h1_sales >= 1000 AND h2_sales > h1_sales ORDER BY h2_vs_h1_pct DESC LIMIT 15

### Example 98

Question:
In 2009, which product categories depended most heavily on a single quarter for their annual sales?

SQL:
WITH cat_q AS (SELECT pc.ProductCategoryName, QUARTER(f.DateKey) AS q, SUM(f.SalesAmount) AS q_sales FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON p.ProductKey = f.ProductKey JOIN internal.retail.DimProductSubcategory AS ps ON ps.ProductSubcategoryKey = p.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON pc.ProductCategoryKey = ps.ProductCategoryKey WHERE YEAR(f.DateKey) = 2009 GROUP BY pc.ProductCategoryName, q) SELECT ProductCategoryName, MAX(q_sales) / SUM(q_sales) * 100 AS peak_quarter_share_pct, MAX_BY(q, q_sales) AS peak_quarter FROM cat_q GROUP BY ProductCategoryName ORDER BY peak_quarter_share_pct DESC

### Example 99

Question:
For each product category, how much bigger is an average weekend day compared to an average weekday?

SQL:
WITH daily AS (SELECT pc.ProductCategoryName, f.DateKey, d.IsWorkDay, SUM(f.SalesAmount) AS day_sales FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimDate AS d ON d.DateKey = f.DateKey JOIN internal.retail.DimProduct AS p ON p.ProductKey = f.ProductKey JOIN internal.retail.DimProductSubcategory AS ps ON ps.ProductSubcategoryKey = p.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON pc.ProductCategoryKey = ps.ProductCategoryKey GROUP BY pc.ProductCategoryName, f.DateKey, d.IsWorkDay) SELECT ProductCategoryName, AVG(CASE WHEN IsWorkDay = 'WeekEnd' THEN day_sales ELSE NULL END) AS avg_weekend_day_sales, AVG(CASE WHEN IsWorkDay = 'WorkDay' THEN day_sales ELSE NULL END) AS avg_weekday_sales, (AVG(CASE WHEN IsWorkDay = 'WeekEnd' THEN day_sales ELSE NULL END) - AVG(CASE WHEN IsWorkDay = 'WorkDay' THEN day_sales ELSE NULL END)) * 100.0 / NULLIF(AVG(CASE WHEN IsWorkDay = 'WorkDay' THEN day_sales ELSE NULL END), 0) AS weekend_lift_pct FROM daily GROUP BY ProductCategoryName ORDER BY weekend_lift_pct DESC

### Example 100

Question:
Who are our true power customers — people who are both in the top 10% by order count AND top 10% by average order size?

SQL:
WITH customers AS (
  SELECT CustomerKey, COUNT(DISTINCT SalesOrderNumber) AS orders,
         SUM(SalesAmount) / NULLIF(COUNT(DISTINCT SalesOrderNumber),0) AS aov
  FROM internal.retail.FactOnlineSales GROUP BY CustomerKey
), ranked AS (
  SELECT customers.*, ROW_NUMBER() OVER (ORDER BY orders,CustomerKey) AS order_rank,
         ROW_NUMBER() OVER (ORDER BY aov,CustomerKey) AS aov_rank, COUNT(*) OVER () AS population
  FROM customers
), thresholds AS (
  SELECT MAX(CASE WHEN order_rank=FLOOR(9*population/10.0)+1 THEN orders END) AS order_p90,
         MAX(CASE WHEN aov_rank=FLOOR(9*population/10.0)+1 THEN aov END) AS aov_p90
  FROM ranked
)
SELECT CONCAT(c.FirstName,' ',c.LastName) AS customer_name, u.orders,u.aov,
       u.orders*u.aov AS lifetime_value
FROM customers u CROSS JOIN thresholds t
JOIN internal.retail.DimCustomer c ON c.CustomerKey=u.CustomerKey
WHERE u.orders>=t.order_p90 AND u.aov>=t.aov_p90
ORDER BY lifetime_value DESC
