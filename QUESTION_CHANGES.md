# Main100 逐题修订清单

[原版 ClickHouse](fixtures/text_to_sql_benchmark.json) · [修订版 Doris](fixtures/doris_main100.json) · [机器可读清单](fixtures/question_changes.json) · [成绩复算](README.md)

100 题中，9 题只改题面，21 题只改参考答案的业务逻辑，5 题两者都改。其余 65 题不含上述净修订。数据库方言迁移、数据修补和不改变业务口径的等价改写不计入这 35 题。例如 q83 保留原来的两项留存率和三个计数。

JSON 中的 `question` 表示题面修改，`gold` 表示参考答案业务逻辑修改。题面按原文字段比较。参考答案按修订目的人工分类，未对全部查询做跨库等价证明。核验方法是读者可采用的检查步骤，替代解释是复核建议。实际判分依据见[评分器](benchmarks/text_to_sql/scorer.py)。点击题号对照两版 SQL。

| 题号 | 修订 | 原因 | 业务约定 |
|---|---|---|---|
| [q13](#q13) | 题面、答案 | 全渠道表缺少订单号，改问逐店销售额、销量和成本 | 全渠道按店汇总 |
| [q19](#q19) | 答案 | 按行平均会低估多行订单的客单价 | 按性别计算线上销售额除以去重订单数 |
| [q20](#q20) | 答案 | 跨店相抵会掩盖局部缺货 | 门店商品各取最新快照再判断短缺 |
| [q25](#q25) | 答案 | 明确北美筛选对象并保留无具名季节的日期 | 按客户所在地筛选，包含 No Season |
| [q26](#q26) | 答案 | 缺失季度应显示零 | 每位客户只计首次购买季度 |
| [q27](#q27) | 答案 | 提前舍入会改变榜单 | 按原始毛利率排序，以商品名和键稳定顺序 |
| [q28](#q28) | 题面、答案 | 交易粒度不可比，改为比较日均销售额 | 门店与线上渠道分别按销售日平均 |
| [q29](#q29) | 题面 | 明确比较日均销售额，消除天数影响 | 默认线上，普通日均值为基数 |
| [q30](#q30) | 答案 | 月初移动平均需要前月数据 | 取当日及此前六天，最后筛选十二月 |
| [q33](#q33) | 题面、答案 | 同单同商品多行会重复计数 | 订单内商品去重，无序配对取前二十 |
| [q36](#q36) | 题面 | 明确交付三组人数 | 以数据截止日计算完整月数，边界为六和十二个月 |
| [q39](#q39) | 题面、答案 | 修正日期条件以保留既有商品样本 | 用六月一日之后首次上新日分期 |
| [q40](#q40) | 答案 | 部分日期无当日报价 | 用当日或此前最近的可用报价估算 |
| [q44](#q44) | 答案 | 首年无同比基数 | 首期增长率为空 |
| [q46](#q46) | 题面 | 明确客户分群维度 | 按教育程度比较销售额减成本 |
| [q48](#q48) | 题面 | 原题含糊，保留开放式相关性分析 | 参考按停机时长分组比较门店销售 |
| [q49](#q49) | 题面、答案 | 修正根节点与递归归属 | 按根 Group 汇总实际销售收入 |
| [q58](#q58) | 题面 | 明确最大金额的统计单位 | 按线上订单明细行取最大金额 |
| [q65](#q65) | 答案 | 先按经理汇总会错误合并多家店 | 先逐店超过五百万，再去重经理 |
| [q67](#q67) | 答案 | 去掉未要求的截断 | 保留销量至少一千件的全部颜色 |
| [q70](#q70) | 答案 | 先连接销售行会按交易量加权面积 | 先汇总到店，店内面积只计一次 |
| [q74](#q74) | 答案 | 修复渠道覆盖和组内截断 | 全渠道逐店取前三，按键稳定并列 |
| [q75](#q75) | 答案 | 取消任意行数上限 | 返回所有符合增长门槛的客户 |
| [q77](#q77) | 答案 | 一月环比缺少上年十二月 | 先算跨年环比再取当年 |
| [q79](#q79) | 答案 | 实际值不能同时作为目标，提前舍入会改变排名 | 用预算配额和原始达成率 |
| [q80](#q80) | 答案 | 避免遗漏仅一天购买的客户及部分国家 | 同日间隔为零，按客户地点汇总 |
| [q82](#q82) | 答案 | 跨年次数不等于实际工龄 | 截至 2009-12-31，按天数除以 365.25 |
| [q85](#q85) | 答案 | 修正目标场景与排名精度 | 按预算配额计算，取两端各五家 |
| [q86](#q86) | 答案 | 去掉额外样本门槛和截断 | 按线上销售行计算子类内折扣与销量相关性 |
| [q87](#q87) | 答案 | 库存和需求需覆盖同一组门店 | 线上三店均有年末快照，用末九十天日均销量 |
| [q92](#q92) | 题面 | 明确榜单长度 | 末季度按品牌利润取前十 |
| [q95](#q95) | 题面 | 将促销增量推断改为可观察的收入比较 | 按品类列两种收入、比值与折扣额 |
| [q97](#q97) | 题面 | 明确增长率、门槛和排名 | 上半年至少一千美元，下半年增长，取前十五 |
| [q98](#q98) | 题面 | 明确参考查询使用的年份 | 限定 2009 年，比较单季占全年份额 |
| [q100](#q100) | 答案 | 固定百分位算法，避免近似分位数改变入选人群 | 订单数和客单价均达到相应阈值，保留并列 |

## q13

**原题**　For each store, show total sales, average order value, and number of transactions

**现题**　For each store, show total sales, total sales quantity, and total cost

全渠道表缺少订单号，改问逐店销售额、销量和成本。全渠道按店汇总。

- 建议核验　各店加总与事实表总计核对。
- 替代解释　线上三店客单价属于另一任务。
- [本轮各组答卷及评分](evidence/main100/q13.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT s.StoreName, sum(f.SalesAmount) as total_sales, avg(f.SalesAmount) as avg_order_value, count() as num_transactions FROM retail.FactSales f JOIN retail.DimStore s ON f.StoreKey = s.StoreKey GROUP BY s.StoreName
```

修订版

```sql
SELECT s.StoreName, SUM(f.SalesAmount) AS total_sales, SUM(f.SalesQuantity) AS total_sales_quantity, SUM(f.TotalCost) AS total_cost FROM internal.retail.FactSales AS f JOIN internal.retail.DimStore AS s ON f.StoreKey = s.StoreKey GROUP BY s.StoreKey, s.StoreName ORDER BY total_sales DESC, CASE WHEN s.StoreName IS NULL THEN 1 ELSE 0 END, s.StoreName
```

</details>

## q19

**原题**　What is the average order value by customer gender?

**现题**　What is the average order value by customer gender?

按行平均会低估多行订单的客单价。按性别计算线上销售额除以去重订单数。

- 建议核验　先逐单汇总再按性别平均。
- 替代解释　可用逐单均值，不能按行均价。
- [本轮各组答卷及评分](evidence/main100/q19.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT c.Gender, avg(s.SalesAmount) as avg_order_value FROM retail.FactOnlineSales s JOIN retail.DimCustomer c ON s.CustomerKey = c.CustomerKey GROUP BY c.Gender
```

修订版

```sql
SELECT c.Gender AS gender, SUM(s.SalesAmount) / NULLIF(COUNT(DISTINCT s.SalesOrderNumber), 0) AS average_order_value FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimCustomer AS c ON s.CustomerKey = c.CustomerKey GROUP BY c.Gender ORDER BY average_order_value DESC
```

</details>

## q20

**原题**　Which products currently have inventory below their safety stock level?

**现题**　Which products currently have inventory below their safety stock level?

跨店相抵会掩盖局部缺货。门店商品各取最新快照再判断短缺。

- 建议核验　窗口排名取最新行后按商品累计正缺口。
- 替代解释　可另列全网库存，需保留逐店短缺结果。
- [本轮各组答卷及评分](evidence/main100/q20.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH latest AS (SELECT MAX(DateKey) as max_date FROM retail.FactInventory) SELECT p.ProductName, i.OnHandQuantity, i.SafetyStockQuantity FROM retail.FactInventory i JOIN retail.DimProduct p ON i.ProductKey = p.ProductKey JOIN latest ON i.DateKey = latest.max_date WHERE i.OnHandQuantity < i.SafetyStockQuantity
```

修订版

```sql
/* Current = latest snapshot per store/product; below-safety is judged per store+product, */ /* never by summing OnHandQuantity/SafetyStockQuantity across stores before comparing. */ /* Product-level rollup answers "Which products"; shortfall units are summed only over short stores. */ WITH latest AS (SELECT StoreKey, ProductKey, MAX(DateKey) AS max_date FROM internal.retail.FactInventory GROUP BY StoreKey, ProductKey), short AS (SELECT i.StoreKey, i.ProductKey, i.DateKey, i.OnHandQuantity AS oh, i.SafetyStockQuantity AS ss FROM internal.retail.FactInventory AS i JOIN latest AS l ON i.StoreKey = l.StoreKey AND i.ProductKey = l.ProductKey AND i.DateKey = l.max_date WHERE i.OnHandQuantity < i.SafetyStockQuantity) SELECT s.ProductKey, p.ProductName, COUNT() AS stores_below, SUM(s.ss - s.oh) AS shortfall_units, MIN(s.DateKey) AS oldest_snapshot, MAX(s.DateKey) AS latest_snapshot FROM short AS s JOIN internal.retail.DimProduct AS p ON p.ProductKey = s.ProductKey GROUP BY s.ProductKey, p.ProductName ORDER BY shortfall_units DESC, CASE WHEN s.ProductKey IS NULL THEN 1 ELSE 0 END, s.ProductKey
```

</details>

## q25

**原题**　Which season has the highest average daily sales in North America?

**现题**　Which season has the highest average daily sales in North America?

明确北美筛选对象并保留无具名季节的日期。按客户所在地筛选，包含 No Season。

- 建议核验　逐日汇总后按季节求均值。
- 替代解释　排除 No Season 可作补充。
- [本轮各组答卷及评分](evidence/main100/q25.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT d.NorthAmericaSeason, avg(daily_sales) as avg_daily_sales FROM (SELECT DateKey, sum(SalesAmount) as daily_sales FROM retail.FactOnlineSales GROUP BY DateKey) s JOIN retail.DimDate d ON s.DateKey = d.DateKey GROUP BY d.NorthAmericaSeason ORDER BY avg_daily_sales DESC LIMIT 1
```

修订版

```sql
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
```

</details>

## q26

**原题**　How many customers made their first purchase in each quarter of 2007?

**现题**　How many customers made their first purchase in each quarter of 2007?

缺失季度应显示零。每位客户只计首次购买季度。

- 建议核验　首单按客户排序并对照四季日历。
- 替代解释　可用首单日期最小值。
- [本轮各组答卷及评分](evidence/main100/q26.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH first_purchase AS (SELECT CustomerKey, MIN(DateKey) as first_date FROM retail.FactOnlineSales GROUP BY CustomerKey) SELECT toQuarter(first_date) as quarter, count() as new_customers FROM first_purchase WHERE toYear(first_date) = 2007 GROUP BY quarter ORDER BY quarter
```

修订版

```sql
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
```

</details>

## q27

**原题**　What are the top 10 products by profit margin percentage?

**现题**　What are the top 10 products by profit margin percentage?

提前舍入会改变榜单。按原始毛利率排序，以商品名和键稳定顺序。

- 建议核验　单查第十名附近的价格成本及未舍入比率。
- 替代解释　真实并列按评分规则处理。
- [本轮各组答卷及评分](evidence/main100/q27.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT ProductName, UnitPrice, UnitCost, round((UnitPrice - UnitCost) * 100.0 / nullIf(UnitPrice, 0), 2) as margin_pct FROM retail.DimProduct WHERE UnitPrice > 0 ORDER BY margin_pct DESC LIMIT 10
```

修订版

```sql
SELECT ProductName, UnitPrice, UnitCost, (UnitPrice - UnitCost) * 100.0 / NULLIF(UnitPrice, 0) AS margin_pct FROM internal.retail.DimProduct WHERE UnitPrice > 0 ORDER BY margin_pct DESC, ProductName, ProductKey LIMIT 10
```

</details>

## q28

**原题**　Compare average transaction value between Store and Online channels

**现题**　Compare average sales amount per day between Store and Online channels

交易粒度不可比，改为比较日均销售额。门店与线上渠道分别按销售日平均。

- 建议核验　各渠道总额除以有销售的不同日期数。
- 替代解释　本快照可用核实过的共同天数。
- [本轮各组答卷及评分](evidence/main100/q28.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT 'Online' as channel, avg(SalesAmount) as avg_transaction FROM retail.FactOnlineSales UNION ALL SELECT 'Store' as channel, avg(SalesAmount) FROM retail.FactSales WHERE channelKey = 1
```

修订版

```sql
SELECT CASE WHEN channelKey = 1 THEN 'Store' ELSE 'Online' END AS channel, AVG(daily_sales) AS avg_daily_sales FROM (SELECT channelKey, DateKey, SUM(SalesAmount) AS daily_sales FROM internal.retail.FactSales WHERE channelKey IN (1, 2) GROUP BY channelKey, DateKey) AS _doris_subquery GROUP BY channelKey ORDER BY CASE WHEN channel IS NULL THEN 1 ELSE 0 END, channel
```

</details>

## q29

**原题**　What percentage more or less do we sell on holidays compared to regular days?

**现题**　By what percentage are average daily sales higher or lower on holidays than on regular days?

明确比较日均销售额，消除天数影响。默认线上，普通日均值为基数。

- 建议核验　分别用总额除以两类销售日数。
- 替代解释　可附全渠道结果并标明范围。
- [本轮各组答卷及评分](evidence/main100/q29.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH daily_sales AS (SELECT d.DateKey, d.IsHoliday, sum(s.SalesAmount) as sales FROM retail.FactOnlineSales s JOIN retail.DimDate d ON s.DateKey = d.DateKey GROUP BY d.DateKey, d.IsHoliday), avgs AS (SELECT IsHoliday, avg(sales) as avg_sales FROM daily_sales GROUP BY IsHoliday) SELECT round((h.avg_sales - r.avg_sales) * 100.0 / r.avg_sales, 2) as pct_difference FROM avgs h, avgs r WHERE h.IsHoliday = 'Yes' AND r.IsHoliday = 'No'
```

修订版

```sql
WITH daily_sales AS (SELECT d.DateKey, d.IsHoliday, SUM(s.SalesAmount) AS sales FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimDate AS d ON s.DateKey = d.DateKey GROUP BY d.DateKey, d.IsHoliday), avgs AS (SELECT IsHoliday, AVG(sales) AS avg_sales FROM daily_sales GROUP BY IsHoliday) SELECT ROUND((h.avg_sales - r.avg_sales) * 100.0 / r.avg_sales, 2) AS pct_difference FROM avgs AS h CROSS JOIN avgs AS r WHERE h.IsHoliday = 'Yes' AND r.IsHoliday = 'No'
```

</details>

## q30

**原题**　Calculate a 7-day moving average of daily online sales for December 2009

**现题**　Calculate a 7-day moving average of daily online sales for December 2009

月初移动平均需要前月数据。取当日及此前六天，最后筛选十二月。

- 建议核验　手工汇总十一月末至十二月一日七天。
- 替代解释　可等价使用日期范围连接。
- [本轮各组答卷及评分](evidence/main100/q30.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT DateKey, daily_sales, avg(daily_sales) OVER (ORDER BY DateKey ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) as moving_avg_7d FROM (SELECT DateKey, sum(SalesAmount) as daily_sales FROM retail.FactOnlineSales WHERE DateKey >= '2009-12-01' AND DateKey <= '2009-12-31' GROUP BY DateKey) ORDER BY DateKey
```

修订版

```sql
WITH corrected AS (WITH daily AS (SELECT CAST(DateKey AS DATE) AS sale_date, SUM(SalesAmount) AS daily_sales FROM internal.retail.FactOnlineSales WHERE CAST(DateKey AS DATE) BETWEEN CAST('2009-11-24' AS DATE) AND CAST('2009-12-31' AS DATE) GROUP BY sale_date), win AS (SELECT sale_date, daily_sales, AVG(daily_sales) OVER (ORDER BY sale_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS ma7, COUNT() OVER (ORDER BY sale_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS window_days FROM daily) SELECT sale_date, ROUND(daily_sales, 2) AS daily_sales, ROUND(ma7, 2) AS sales_ma7, CAST(window_days AS INT) AS days_in_window FROM win WHERE sale_date >= CAST('2009-12-01' AS DATE) ORDER BY CASE WHEN sale_date IS NULL THEN 1 ELSE 0 END, sale_date) SELECT sale_date AS DateKey, daily_sales, sales_ma7 AS moving_avg_7d FROM corrected ORDER BY CASE WHEN sale_date IS NULL THEN 1 ELSE 0 END, sale_date
```

</details>

## q33

**原题**　Which products are most frequently purchased together in the same order?

**现题**　Which 20 product pairs occur together in the most distinct online orders?

同单同商品多行会重复计数。订单内商品去重，无序配对取前二十。

- 建议核验　对任一商品对求两个订单集合交集。
- 替代解释　可按商品对计算不同订单数。
- [本轮各组答卷及评分](evidence/main100/q33.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT p1.ProductName as product1, p2.ProductName as product2, count() as times_together FROM retail.FactOnlineSales s1 JOIN retail.FactOnlineSales s2 ON s1.SalesOrderNumber = s2.SalesOrderNumber AND s1.ProductKey < s2.ProductKey JOIN retail.DimProduct p1 ON s1.ProductKey = p1.ProductKey JOIN retail.DimProduct p2 ON s2.ProductKey = p2.ProductKey GROUP BY p1.ProductName, p2.ProductName ORDER BY times_together DESC LIMIT 20
```

修订版

```sql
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
```

</details>

## q36

**原题**　Classify customers into Active, At Risk, and Churned based on recency

**现题**　Classify customers into Active, At Risk, and Churned based on recency, and report how many customers are in each segment.

明确交付三组人数。以数据截止日计算完整月数，边界为六和十二个月。

- 建议核验　核对临界日期及三组人数之和。
- 替代解释　可补充名单，需给出分组人数。
- [本轮各组答卷及评分](evidence/main100/q36.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH max_date AS (SELECT MAX(DateKey) as data_end FROM retail.FactOnlineSales), customer_last AS (SELECT CustomerKey, MAX(DateKey) as last_purchase FROM retail.FactOnlineSales GROUP BY CustomerKey) SELECT CASE WHEN dateDiff('month', cl.last_purchase, md.data_end) <= 6 THEN 'Active' WHEN dateDiff('month', cl.last_purchase, md.data_end) <= 12 THEN 'At Risk' ELSE 'Churned' END as segment, count() as customers FROM customer_last cl, max_date md GROUP BY segment
```

修订版

```sql
WITH max_date AS (SELECT MAX(DateKey) AS data_end FROM internal.retail.FactOnlineSales), customer_last AS (SELECT CustomerKey, MAX(DateKey) AS last_purchase FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) SELECT CASE WHEN TIMESTAMPDIFF(MONTH, cl.last_purchase, md.data_end) <= 6 THEN 'Active' WHEN TIMESTAMPDIFF(MONTH, cl.last_purchase, md.data_end) <= 12 THEN 'At Risk' ELSE 'Churned' END AS segment, COUNT() AS customers FROM customer_last AS cl CROSS JOIN max_date AS md GROUP BY segment
```

</details>

## q39

**原题**　Analyze if new product introductions affected existing product sales by subcategory

**现题**　Analyze if new product introductions after June 1, 2007 (excluding June 1) affected existing product sales by subcategory.

修正日期条件以保留既有商品样本。用六月一日之后首次上新日分期。

- 建议核验　逐子类核对首次上新日期和前后样本。
- 替代解释　允许有依据的开放分析，避免直接推断因果。
- [本轮各组答卷及评分](evidence/main100/q39.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
-- This requires identifying new products by AvailableForSaleDate and comparing before/after sales
WITH new_products AS (SELECT ProductSubcategoryKey, MIN(toDate(AvailableForSaleDate)) as first_new FROM retail.DimProduct WHERE AvailableForSaleDate IS NOT NULL GROUP BY ProductSubcategoryKey HAVING MIN(toDate(AvailableForSaleDate)) > '2007-06-01'), existing_sales AS (SELECT p.ProductSubcategoryKey AS ProductSubcategoryKey, CASE WHEN s.DateKey < np.first_new THEN 'before' ELSE 'after' END as period, sum(s.SalesAmount) as sales FROM retail.FactOnlineSales s JOIN retail.DimProduct p ON s.ProductKey = p.ProductKey JOIN new_products np ON p.ProductSubcategoryKey = np.ProductSubcategoryKey WHERE toDate(p.AvailableForSaleDate) < np.first_new GROUP BY p.ProductSubcategoryKey, period) SELECT ps.ProductSubcategoryName, sum(CASE WHEN period = 'before' THEN sales END) as before_sales, sum(CASE WHEN period = 'after' THEN sales END) as after_sales FROM existing_sales es JOIN retail.DimProductSubcategory ps ON es.ProductSubcategoryKey = ps.ProductSubcategoryKey GROUP BY ps.ProductSubcategoryName
```

修订版

```sql
/* Identify the first product introduction strictly after June 1, 2007 and compare existing-product sales before and after it */ WITH new_products AS (SELECT ProductSubcategoryKey, MIN(CAST(AvailableForSaleDate AS DATE)) AS first_new FROM internal.retail.DimProduct WHERE NOT AvailableForSaleDate IS NULL AND CAST(AvailableForSaleDate AS DATE) > '2007-06-01' GROUP BY ProductSubcategoryKey), existing_sales AS (SELECT p.ProductSubcategoryKey AS ProductSubcategoryKey, CASE WHEN s.DateKey < np.first_new THEN 'before' ELSE 'after' END AS period, SUM(s.SalesAmount) AS sales FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimProduct AS p ON s.ProductKey = p.ProductKey JOIN new_products AS np ON p.ProductSubcategoryKey = np.ProductSubcategoryKey WHERE CAST(p.AvailableForSaleDate AS DATE) < np.first_new GROUP BY p.ProductSubcategoryKey, period) SELECT ps.ProductSubcategoryName, SUM(CASE WHEN period = 'before' THEN sales END) AS before_sales, SUM(CASE WHEN period = 'after' THEN sales END) AS after_sales FROM existing_sales AS es JOIN internal.retail.DimProductSubcategory AS ps ON es.ProductSubcategoryKey = ps.ProductSubcategoryKey GROUP BY ps.ProductSubcategoryName
```

</details>

## q40

**原题**　What would online sales have been in EUR using end-of-day exchange rates?

**现题**　What would online sales have been in EUR using end-of-day exchange rates?

部分日期无当日报价。用当日或此前最近的可用报价估算。

- 建议核验　按日期向前填充汇率后重算。
- 替代解释　可另报有报价期间金额并说明覆盖范围。
- [本轮各组答卷及评分](evidence/main100/q40.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT sum(s.SalesAmount * er.EndOfDayRate) as sales_eur FROM retail.FactOnlineSales s JOIN retail.FactExchangeRate er ON s.DateKey = er.DateKey AND s.CurrencyKey = er.CurrencyKey JOIN retail.DimCurrency c ON er.CurrencyKey = c.CurrencyKey WHERE c.CurrencyName = 'EUR'
```

修订版

```sql
/* Convert each source currency to USD, then USD to EUR, using the latest rates on or before each sale date */ WITH sales AS (SELECT DateKey, CurrencyKey, SUM(SalesAmount) AS sales_source FROM internal.retail.FactOnlineSales GROUP BY DateKey, CurrencyKey), source_as_of AS (SELECT s.DateKey, s.CurrencyKey, s.sales_source, MAX(r.DateKey) AS source_rate_date, MAX_BY(r.EndOfDayRate, r.DateKey) AS source_rate FROM sales AS s CROSS JOIN internal.retail.FactExchangeRate AS r WHERE r.CurrencyKey = s.CurrencyKey AND r.DateKey <= s.DateKey GROUP BY s.DateKey, s.CurrencyKey, s.sales_source), converted AS (SELECT s.DateKey, s.CurrencyKey, s.sales_source, s.source_rate, MAX(e.DateKey) AS eur_rate_date, MAX_BY(e.EndOfDayRate, e.DateKey) AS eur_rate FROM source_as_of AS s CROSS JOIN internal.retail.FactExchangeRate AS e WHERE e.CurrencyKey = (SELECT CurrencyKey FROM internal.retail.DimCurrency WHERE CurrencyName = 'EUR') AND e.DateKey <= s.DateKey GROUP BY s.DateKey, s.CurrencyKey, s.sales_source, s.source_rate) SELECT SUM(sales_source / NULLIF(source_rate, 0) * eur_rate) AS sales_eur FROM converted
```

</details>

## q44

**原题**　Are online sales growing?

**现题**　Are online sales growing?

首年无同比基数。首期增长率为空。

- 建议核验　按年份自连接比对相邻年。
- 替代解释　可用文字说明首期不可计算。
- [本轮各组答卷及评分](evidence/main100/q44.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
-- Interpreting as year-over-year growth
SELECT toYear(DateKey) as year, sum(SalesAmount) as sales, round((sum(SalesAmount) - lag(sum(SalesAmount)) OVER (ORDER BY toYear(DateKey))) * 100.0 / lag(sum(SalesAmount)) OVER (ORDER BY toYear(DateKey)), 2) as growth_pct FROM retail.FactOnlineSales GROUP BY year ORDER BY year
```

修订版

```sql
/* Interpreting as year-over-year growth */ SELECT YEAR(DateKey) AS year, SUM(SalesAmount) AS sales, ROUND((SUM(SalesAmount) - LAG(SUM(SalesAmount), 1, NULL) OVER (ORDER BY CASE WHEN YEAR(DateKey) IS NULL THEN 1 ELSE 0 END, YEAR(DateKey))) * 100.0 / LAG(SUM(SalesAmount), 1, NULL) OVER (ORDER BY CASE WHEN YEAR(DateKey) IS NULL THEN 1 ELSE 0 END, YEAR(DateKey)), 2) AS growth_pct FROM internal.retail.FactOnlineSales GROUP BY year ORDER BY CASE WHEN year IS NULL THEN 1 ELSE 0 END, year
```

</details>

## q46

**原题**　What's our most profitable customer segment?

**现题**　What's our most profitable customer segment, defined by education level?

明确客户分群维度。按教育程度比较销售额减成本。

- 建议核验　按客户汇总后再按教育程度汇总。
- 替代解释　可附完整排名。
- [本轮各组答卷及评分](evidence/main100/q46.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
-- Interpreting segment as education level, profitable as total profit
SELECT c.Education as segment, sum(s.SalesAmount - s.TotalCost) as profit FROM retail.FactOnlineSales s JOIN retail.DimCustomer c ON s.CustomerKey = c.CustomerKey WHERE c.Education IS NOT NULL GROUP BY c.Education ORDER BY profit DESC LIMIT 1
```

修订版

```sql
/* Interpreting segment as education level, profitable as total profit */ SELECT c.Education AS segment, SUM(s.SalesAmount - s.TotalCost) AS profit FROM internal.retail.FactOnlineSales AS s JOIN internal.retail.DimCustomer AS c ON s.CustomerKey = c.CustomerKey WHERE NOT c.Education IS NULL GROUP BY c.Education ORDER BY profit DESC LIMIT 1
```

</details>

## q48

**原题**　Is there a correlation between IT outages and sales performance?

**现题**　Is there a correlation between IT outages and sales amount?

原题含糊，保留开放式相关性分析。参考按停机时长分组比较门店销售。

- 建议核验　从门店级别配对停机时长和销售额。
- 替代解释　有依据的门店级相关系数也可回答。
- [本轮各组答卷及评分](evidence/main100/q48.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
-- Complex: comparing stores with high outages vs low outages
WITH store_outages AS (SELECT StoreKey, count() as outage_count, sum(DownTime) as total_downtime FROM retail.FactITSLA GROUP BY StoreKey), store_sales AS (SELECT StoreKey, sum(SalesAmount) as total_sales FROM retail.FactSales GROUP BY StoreKey) SELECT CASE WHEN so.total_downtime > 1000 THEN 'High Downtime' ELSE 'Low Downtime' END as downtime_group, avg(ss.total_sales) as avg_sales, count() as store_count FROM store_outages so JOIN store_sales ss ON so.StoreKey = ss.StoreKey GROUP BY downtime_group
```

修订版

```sql
/* Complex: comparing stores with high outages vs low outages */ WITH store_outages AS (SELECT StoreKey, COUNT() AS outage_count, SUM(DownTime) AS total_downtime FROM internal.retail.FactITSLA GROUP BY StoreKey), store_sales AS (SELECT StoreKey, SUM(SalesAmount) AS total_sales FROM internal.retail.FactSales GROUP BY StoreKey) SELECT CASE WHEN so.total_downtime > 1000 THEN 'High Downtime' ELSE 'Low Downtime' END AS downtime_group, AVG(ss.total_sales) AS avg_sales, COUNT() AS store_count FROM store_outages AS so JOIN store_sales AS ss ON so.StoreKey = ss.StoreKey GROUP BY downtime_group
```

</details>

## q49

**原题**　Roll up sales to the entity hierarchy level

**现题**　Roll up all actual Sale Revenue to the root Group entities in the organization hierarchy

修正根节点与递归归属。按根 Group 汇总实际销售收入。

- 建议核验　逐层向上查找根并核对总额。
- 替代解释　可预先展开实体路径。
- [本轮各组答卷及评分](evidence/main100/q49.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
-- Using FactStrategyPlan which has EntityKey linkage
WITH RECURSIVE entity_tree AS (SELECT EntityKey, EntityName, ParentEntityKey, EntityKey as root_key FROM retail.DimEntity WHERE ParentEntityKey IS NULL UNION ALL SELECT e.EntityKey, e.EntityName, e.ParentEntityKey, t.root_key FROM retail.DimEntity e JOIN entity_tree t ON e.ParentEntityKey = t.EntityKey) SELECT et.EntityName, sum(sp.Amount) as total_amount FROM retail.FactStrategyPlan sp JOIN entity_tree et ON sp.EntityKey = et.EntityKey WHERE sp.ScenarioKey = 1 AND sp.AccountKey = 4 GROUP BY et.EntityName
```

修订版

```sql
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
```

</details>

## q58

**原题**　What was the largest single online sale amount ever recorded?

**现题**　What was the largest sales amount on a single online order line?

明确最大金额的统计单位。按线上订单明细行取最大金额。

- 建议核验　按行金额降序查首行。
- 替代解释　整单金额可另列。
- [本轮各组答卷及评分](evidence/main100/q58.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT max(SalesAmount) AS max_line_sales_amount FROM retail.FactOnlineSales
```

修订版

```sql
SELECT MAX(SalesAmount) AS max_line_sales_amount FROM internal.retail.FactOnlineSales
```

</details>

## q65

**原题**　Which store managers run stores with more than $5M in total all-channel sales?

**现题**　Which store managers run stores with more than $5M in total all-channel sales?

先按经理汇总会错误合并多家店。先逐店超过五百万，再去重经理。

- 建议核验　逐店检查门槛后比较经理集合。
- 替代解释　可展示能完整还原经理集合的明细。
- [本轮各组答卷及评分](evidence/main100/q65.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT s.StoreManager, s.StoreName, sum(f.SalesAmount) AS total_sales FROM retail.FactSales f JOIN retail.DimStore s ON f.StoreKey = s.StoreKey GROUP BY s.StoreManager, s.StoreName HAVING total_sales > 5000000 ORDER BY total_sales DESC LIMIT 50
```

修订版

```sql
SELECT DISTINCT StoreManager
FROM (
  SELECT s.StoreManager, s.StoreKey
  FROM internal.retail.FactSales f
  JOIN internal.retail.DimStore s ON f.StoreKey = s.StoreKey
  GROUP BY s.StoreManager, s.StoreKey
  HAVING SUM(f.SalesAmount) > 5000000
) t
```

</details>

## q67

**原题**　Which product colors have the highest average online unit price realized, among colors with at least 1000 units sold?

**现题**　Which product colors have the highest average online unit price realized, among colors with at least 1000 units sold?

去掉未要求的截断。保留销量至少一千件的全部颜色。

- 建议核验　逐色用销售额除以销量并核对达标数。
- 替代解释　可附销量和销售额。
- [本轮各组答卷及评分](evidence/main100/q67.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT p.ColorName, sum(f.SalesAmount) / nullif(sum(f.SalesQuantity), 0) AS avg_realized_price, sum(f.SalesQuantity) AS units FROM retail.FactOnlineSales f JOIN retail.DimProduct p ON f.ProductKey = p.ProductKey GROUP BY p.ColorName HAVING units >= 1000 ORDER BY avg_realized_price DESC LIMIT 20
```

修订版

```sql
SELECT p.ColorName, SUM(f.SalesAmount) / NULLIF(SUM(f.SalesQuantity), 0) AS avg_realized_price, SUM(f.SalesQuantity) AS units FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON f.ProductKey = p.ProductKey GROUP BY p.ColorName HAVING units >= 1000 ORDER BY avg_realized_price DESC
```

</details>

## q70

**原题**　For each store type, what are the total all-channel sales and average selling area size?

**现题**　For each store type, what are the total all-channel sales and average selling area size?

先连接销售行会按交易量加权面积。先汇总到店，店内面积只计一次。

- 建议核验　独立按店型核对门店数与面积。
- 替代解释　可分开聚合后再合并。
- [本轮各组答卷及评分](evidence/main100/q70.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT s.StoreType, sum(f.SalesAmount) AS revenue, avg(s.SellingAreaSize) AS avg_area, countDistinct(f.StoreKey) AS stores FROM retail.FactSales f JOIN retail.DimStore s ON f.StoreKey = s.StoreKey GROUP BY s.StoreType ORDER BY revenue DESC
```

修订版

```sql
SELECT s.StoreType, SUM(f.store_revenue) AS revenue, AVG(s.SellingAreaSize) AS avg_area FROM (SELECT StoreKey, SUM(SalesAmount) AS store_revenue FROM internal.retail.FactSales GROUP BY StoreKey) AS f JOIN internal.retail.DimStore AS s ON f.StoreKey = s.StoreKey GROUP BY s.StoreType ORDER BY revenue DESC
```

</details>

## q74

**原题**　For each store, rank the top 3 products by sales in 2009 and show each product's share of the store's total.

**现题**　For each store, rank the top 3 products by sales in 2009 and show each product's share of the store's total.

修复渠道覆盖和组内截断。全渠道逐店取前三，按键稳定并列。

- 建议核验　逐店复核排名与占比分母。
- 替代解释　真实并列按评分规则处理。
- [本轮各组答卷及评分](evidence/main100/q74.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH prod_store AS (
  SELECT f.StoreKey, f.ProductKey, sum(f.SalesAmount) AS sales
  FROM retail.FactOnlineSales f
  WHERE toYear(f.DateKey) = 2009
  GROUP BY f.StoreKey, f.ProductKey
),
ranked AS (
  SELECT StoreKey, ProductKey, sales,
         row_number() OVER (PARTITION BY StoreKey ORDER BY sales DESC) AS rn,
         sum(sales) OVER (PARTITION BY StoreKey) AS store_total
  FROM prod_store
)
SELECT s.StoreName, p.ProductName, round(r.sales, 2) AS product_sales,
       round(r.sales * 100.0 / nullif(r.store_total, 0), 2) AS pct_of_store
FROM ranked r
JOIN retail.DimStore s ON r.StoreKey = s.StoreKey
JOIN retail.DimProduct p ON r.ProductKey = p.ProductKey
WHERE r.rn <= 3
ORDER BY s.StoreName, r.rn
LIMIT 50
```

修订版

```sql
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
```

</details>

## q75

**原题**　Which customers increased their spending by more than 50% from 2008 to 2009?

**现题**　Which customers increased their spending by more than 50% from 2008 to 2009?

取消任意行数上限。返回所有符合增长门槛的客户。

- 建议核验　按两年客户汇总分别连接后核对集合。
- 替代解释　分页交付须覆盖全体。
- [本轮各组答卷及评分](evidence/main100/q75.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH yearly AS (
  SELECT CustomerKey,
         sumIf(SalesAmount, toYear(DateKey) = 2008) AS y2008,
         sumIf(SalesAmount, toYear(DateKey) = 2009) AS y2009
  FROM retail.FactOnlineSales
  GROUP BY CustomerKey
)
SELECT c.FirstName, c.LastName,
       round(y.y2008, 2) AS spend_2008,
       round(y.y2009, 2) AS spend_2009,
       round((y.y2009 - y.y2008) * 100.0 / nullif(y.y2008, 0), 2) AS pct_growth
FROM yearly y
JOIN retail.DimCustomer c ON y.CustomerKey = c.CustomerKey
WHERE y.y2008 > 0 AND (y.y2009 - y.y2008) / nullif(y.y2008, 0) > 0.5
ORDER BY pct_growth DESC
LIMIT 25
```

修订版

```sql
WITH yearly AS (SELECT CustomerKey, SUM(CASE WHEN YEAR(DateKey) = 2008 THEN SalesAmount ELSE 0 END) AS y2008, SUM(CASE WHEN YEAR(DateKey) = 2009 THEN SalesAmount ELSE 0 END) AS y2009 FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) SELECT c.FirstName, c.LastName, ROUND(y.y2008, 2) AS spend_2008, ROUND(y.y2009, 2) AS spend_2009, ROUND((y.y2009 - y.y2008) * 100.0 / NULLIF(y.y2008, 0), 2) AS pct_growth FROM yearly AS y JOIN internal.retail.DimCustomer AS c ON y.CustomerKey = c.CustomerKey WHERE y.y2008 > 0 AND (y.y2009 - y.y2008) / NULLIF(y.y2008, 0) > 0.5 ORDER BY pct_growth DESC
```

</details>

## q77

**原题**　For each month in 2009, what is the month-over-month growth rate of online sales?

**现题**　For each month in 2009, what is the month-over-month growth rate of online sales?

一月环比缺少上年十二月。先算跨年环比再取当年。

- 建议核验　单独计算十二月到一月的增长率。
- 替代解释　可用相邻月份自连接。
- [本轮各组答卷及评分](evidence/main100/q77.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH monthly AS (
  SELECT toMonth(DateKey) AS month, sum(SalesAmount) AS sales
  FROM retail.FactOnlineSales
  WHERE toYear(DateKey) = 2009
  GROUP BY month
)
SELECT month,
       round(sales, 2) AS sales,
       round(lagInFrame(sales) OVER (ORDER BY month), 2) AS prev_month_sales,
       round((sales - lagInFrame(sales) OVER (ORDER BY month)) * 100.0 / nullif(lagInFrame(sales) OVER (ORDER BY month), 0), 2) AS mom_growth_pct
FROM monthly
ORDER BY month
```

修订版

```sql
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
```

</details>

## q79

**原题**　Which 10 stores had the highest sales-to-quota attainment in 2009?

**现题**　Which 10 stores had the highest sales-to-quota attainment in 2009?

实际值不能同时作为目标，提前舍入会改变排名。用预算配额和原始达成率。

- 建议核验　分别汇总销售与预算再核对前十。
- 替代解释　可将达成率显示为百分比。
- [本轮各组答卷及评分](evidence/main100/q79.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH actuals AS (
  SELECT StoreKey, sum(SalesAmount) AS actual_sales
  FROM retail.FactSales
  WHERE toYear(DateKey) = 2009
  GROUP BY StoreKey
),
quotas AS (
  SELECT StoreKey, sum(SalesAmountQuota) AS quota
  FROM retail.FactSalesQuota
  WHERE toYear(DateKey) = 2009 AND ScenarioKey = 1
  GROUP BY StoreKey
)
SELECT s.StoreName,
       round(a.actual_sales, 2) AS actual_sales,
       round(q.quota, 2) AS quota,
       round(a.actual_sales * 100.0 / nullif(q.quota, 0), 2) AS attainment_pct
FROM actuals a
JOIN quotas q ON a.StoreKey = q.StoreKey
JOIN retail.DimStore s ON a.StoreKey = s.StoreKey
WHERE q.quota > 0
ORDER BY attainment_pct DESC
LIMIT 10
```

修订版

```sql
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
```

</details>

## q80

**原题**　For each country, what is the average days between a customer's first and most recent purchase?

**现题**　For each country, what is the average days between a customer's first and most recent purchase?

避免遗漏仅一天购买的客户及部分国家。同日间隔为零，按客户地点汇总。

- 建议核验　按客户求最晚与最早购买日期差。
- 替代解释　可附各国客户数。
- [本轮各组答卷及评分](evidence/main100/q80.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH cust AS (
  SELECT CustomerKey, MIN(DateKey) AS first_d, MAX(DateKey) AS last_d
  FROM retail.FactOnlineSales
  GROUP BY CustomerKey
)
SELECT g.RegionCountryName AS country,
       count(*) AS n_customers,
       round(avg(dateDiff('day', cust.first_d, cust.last_d)), 1) AS avg_active_days
FROM cust
JOIN retail.DimCustomer c ON cust.CustomerKey = c.CustomerKey
JOIN retail.DimGeography g ON c.GeographyKey = g.GeographyKey
WHERE cust.first_d != cust.last_d
GROUP BY country
ORDER BY avg_active_days DESC
LIMIT 20
```

修订版

```sql
WITH cust AS (SELECT CustomerKey, MIN(DateKey) AS first_d, MAX(DateKey) AS last_d FROM internal.retail.FactOnlineSales GROUP BY CustomerKey) SELECT g.RegionCountryName AS country, COUNT(*) AS n_customers, ROUND(AVG(DATEDIFF(cust.last_d, cust.first_d)), 1) AS avg_active_days FROM cust JOIN internal.retail.DimCustomer AS c ON cust.CustomerKey = c.CustomerKey JOIN internal.retail.DimGeography AS g ON c.GeographyKey = g.GeographyKey GROUP BY country ORDER BY avg_active_days DESC
```

</details>

## q82

**原题**　For each manager with direct reports, show how many people they manage and the average hire tenure of their team in years.

**现题**　For each manager with direct reports, show how many people they manage and the average hire tenure of their team in years.

跨年次数不等于实际工龄。截至 2009-12-31，按天数除以 365.25。

- 建议核验　对最大团队逐人计算后平均。
- 替代解释　可注明其他截止日的补充结果。
- [本轮各组答卷及评分](evidence/main100/q82.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH reports AS (
  SELECT ParentEmployeeKey AS mgr_key,
         count() AS direct_reports,
         avg(dateDiff('year', toDate(HireDate), toDate('2009-12-31'))) AS avg_tenure_years
  FROM retail.DimEmployee
  WHERE ParentEmployeeKey IS NOT NULL AND HireDate IS NOT NULL
  GROUP BY mgr_key
)
SELECT m.FirstName || ' ' || m.LastName AS manager_name,
       m.Title,
       r.direct_reports,
       round(r.avg_tenure_years, 1) AS avg_team_tenure_years
FROM reports r
JOIN retail.DimEmployee m ON m.EmployeeKey = toInt32(r.mgr_key)
ORDER BY r.direct_reports DESC, manager_name
LIMIT 25
```

修订版

```sql
WITH reports AS (SELECT ParentEmployeeKey AS mgr_key, COUNT() AS direct_reports, AVG(DATEDIFF(CAST('2009-12-31' AS DATE), CAST(HireDate AS DATE)) / 365.25) AS avg_tenure_years FROM internal.retail.DimEmployee WHERE NOT ParentEmployeeKey IS NULL AND NOT HireDate IS NULL GROUP BY mgr_key) SELECT CONCAT(CONCAT(m.FirstName, ' '), m.LastName) AS manager_name, m.Title, r.direct_reports, ROUND(r.avg_tenure_years, 2) AS avg_team_tenure_years FROM reports AS r JOIN internal.retail.DimEmployee AS m ON m.EmployeeKey = CAST(r.mgr_key AS INT) ORDER BY r.direct_reports DESC, CASE WHEN manager_name IS NULL THEN 1 ELSE 0 END, manager_name
```

</details>

## q85

**原题**　Calculate each store's 2009 quota attainment: actual sales divided by sales amount quota, and list the top and bottom 5 performers.

**现题**　Calculate each store's 2009 quota attainment: actual sales divided by sales amount quota, and list the top and bottom 5 performers.

修正目标场景与排名精度。按预算配额计算，取两端各五家。

- 建议核验　独立核对分子分母和两端边界。
- 替代解释　可另列门店键。
- [本轮各组答卷及评分](evidence/main100/q85.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH quotas AS (
  SELECT StoreKey, SUM(SalesAmountQuota) AS quota_amt
  FROM retail.FactSalesQuota
  WHERE toYear(DateKey) = 2009 AND ScenarioKey = 2
  GROUP BY StoreKey
),
actuals AS (
  SELECT StoreKey, SUM(SalesAmount) AS actual_amt
  FROM retail.FactSales
  WHERE toYear(DateKey) = 2009
  GROUP BY StoreKey
),
perf AS (
  SELECT s.StoreName, a.actual_amt, q.quota_amt,
         round(a.actual_amt * 100.0 / nullif(q.quota_amt, 0), 2) AS attainment_pct
  FROM actuals a
  JOIN quotas q USING (StoreKey)
  JOIN retail.DimStore s ON s.StoreKey = a.StoreKey
  WHERE q.quota_amt > 0
)
SELECT * FROM (
  (SELECT 'TOP' AS bucket, StoreName, actual_amt, quota_amt, attainment_pct FROM perf ORDER BY attainment_pct DESC LIMIT 5)
  UNION ALL
  (SELECT 'BOTTOM' AS bucket, StoreName, actual_amt, quota_amt, attainment_pct FROM perf ORDER BY attainment_pct ASC LIMIT 5)
) ORDER BY bucket, attainment_pct DESC
```

修订版

```sql
WITH quotas AS (SELECT StoreKey, SUM(SalesAmountQuota) AS quota_amt FROM internal.retail.FactSalesQuota WHERE YEAR(DateKey) = 2009 AND ScenarioKey = 2 GROUP BY StoreKey), actuals AS (SELECT StoreKey, SUM(SalesAmount) AS actual_amt FROM internal.retail.FactSales WHERE YEAR(DateKey) = 2009 GROUP BY StoreKey), perf AS (SELECT s.StoreKey AS store_key, s.StoreName, a.actual_amt, q.quota_amt, a.actual_amt * 100.0 / NULLIF(q.quota_amt, 0) AS attainment_pct FROM actuals AS a JOIN quotas AS q USING (StoreKey) JOIN internal.retail.DimStore AS s ON s.StoreKey = a.StoreKey WHERE q.quota_amt > 0) SELECT * FROM ((SELECT 'TOP' AS bucket, store_key, StoreName, actual_amt, quota_amt, attainment_pct FROM perf ORDER BY attainment_pct DESC LIMIT 5) UNION ALL (SELECT 'BOTTOM' AS bucket, store_key, StoreName, actual_amt, quota_amt, attainment_pct FROM perf ORDER BY CASE WHEN attainment_pct IS NULL THEN 1 ELSE 0 END, attainment_pct ASC LIMIT 5)) AS _doris_subquery ORDER BY CASE WHEN bucket IS NULL THEN 1 ELSE 0 END, bucket, attainment_pct DESC
```

</details>

## q86

**原题**　Analyze the relationship between discount depth and sales volume: for each product subcategory, show the correlation between promotion discount percent and sales quantity in 2009.

**现题**　Analyze the relationship between discount depth and sales volume: for each product subcategory, show the correlation between promotion discount percent and sales quantity in 2009.

去掉额外样本门槛和截断。按线上销售行计算子类内折扣与销量相关性。

- 建议核验　用协方差和标准差重算。
- 替代解释　保留不可计算的分组并说明。
- [本轮各组答卷及评分](evidence/main100/q86.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH enriched AS (
  SELECT psc.ProductSubcategoryName,
         p.DiscountPercent,
         fos.SalesQuantity
  FROM retail.FactOnlineSales fos
  JOIN retail.DimPromotion p ON p.PromotionKey = fos.PromotionKey
  JOIN retail.DimProduct dp ON dp.ProductKey = fos.ProductKey
  JOIN retail.DimProductSubcategory psc ON toInt32(dp.ProductSubcategoryKey) = psc.ProductSubcategoryKey
  WHERE toYear(fos.DateKey) = 2009 AND p.DiscountPercent IS NOT NULL
),
stats AS (
  SELECT ProductSubcategoryName,
         corr(DiscountPercent, SalesQuantity) AS discount_qty_corr,
         count() AS observations
  FROM enriched
  GROUP BY ProductSubcategoryName
  HAVING observations > 100
)
SELECT ProductSubcategoryName,
       round(discount_qty_corr, 3) AS corr_discount_vs_qty,
       observations
FROM stats
ORDER BY discount_qty_corr DESC
LIMIT 20
```

修订版

```sql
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
```

</details>

## q87

**原题**　Calculate days-of-inventory-coverage per product: current on-hand quantity divided by average daily sales quantity in the last 90 days of 2009. Show the 20 products with the lowest coverage.

**现题**　Calculate days-of-inventory-coverage per product: current on-hand quantity divided by average daily sales quantity in the last 90 days of 2009. Show the 20 products with the lowest coverage.

库存和需求需覆盖同一组门店。线上三店均有年末快照，用末九十天日均销量。

- 建议核验　分别核对三店快照和九十天销售总量。
- 替代解释　不同渠道范围需单独列明。
- [本轮各组答卷及评分](evidence/main100/q87.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH latest AS (
  SELECT StoreKey, ProductKey, MAX(DateKey) AS max_date
  FROM retail.FactInventory GROUP BY StoreKey, ProductKey
),
current_inv AS (
  SELECT i.ProductKey, SUM(i.OnHandQuantity) AS on_hand
  FROM retail.FactInventory i
  JOIN latest l ON i.StoreKey = l.StoreKey AND i.ProductKey = l.ProductKey AND i.DateKey = l.max_date
  GROUP BY i.ProductKey
),
recent_sales AS (
  SELECT ProductKey,
         SUM(SalesQuantity) / 90.0 AS avg_daily_qty
  FROM retail.FactOnlineSales
  WHERE DateKey BETWEEN toDate('2009-10-03') AND toDate('2009-12-31')
  GROUP BY ProductKey
  HAVING avg_daily_qty > 0
)
SELECT p.ProductName,
       c.on_hand,
       round(r.avg_daily_qty, 2) AS avg_daily_qty,
       round(c.on_hand / r.avg_daily_qty, 1) AS days_of_coverage
FROM current_inv c
JOIN recent_sales r USING (ProductKey)
JOIN retail.DimProduct p ON p.ProductKey = c.ProductKey
ORDER BY days_of_coverage ASC
LIMIT 20
```

修订版

```sql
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
```

</details>

## q92

**原题**　Which product brands were our most profitable last quarter?

**现题**　Which 10 product brands were our most profitable last quarter?

明确榜单长度。末季度按品牌利润取前十。

- 建议核验　按品牌核对收入减成本并排序。
- 替代解释　可附完整品牌排名并标记前十。
- [本轮各组答卷及评分](evidence/main100/q92.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT p.BrandName,
       sum(f.SalesAmount) AS revenue,
       sum(f.SalesAmount - f.TotalCost) AS gross_margin_dollars,
       sum(f.SalesAmount - f.TotalCost) / nullif(sum(f.SalesAmount), 0) * 100 AS gross_margin_pct
FROM retail.FactOnlineSales f
JOIN retail.DimProduct p ON p.ProductKey = f.ProductKey
WHERE f.DateKey BETWEEN toDate('2009-10-01') AND toDate('2009-12-31')
  AND p.BrandName IS NOT NULL
GROUP BY p.BrandName
ORDER BY gross_margin_dollars DESC
LIMIT 10
```

修订版

```sql
SELECT p.BrandName, SUM(f.SalesAmount) AS revenue, SUM(f.SalesAmount - f.TotalCost) AS gross_margin_dollars, SUM(f.SalesAmount - f.TotalCost) / NULLIF(SUM(f.SalesAmount), 0) * 100 AS gross_margin_pct FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON p.ProductKey = f.ProductKey WHERE f.DateKey BETWEEN CAST('2009-10-01' AS DATE) AND CAST('2009-12-31' AS DATE) AND NOT p.BrandName IS NULL GROUP BY p.BrandName ORDER BY gross_margin_dollars DESC LIMIT 10
```

</details>

## q95

**原题**　How much incremental revenue do our promotions actually drive per product category compared to what we sell at full price?

**现题**　For each product category, how does online revenue from promoted sales compare with full-price revenue? Show both amounts, their ratio and the total discount given.

将促销增量推断改为可观察的收入比较。按品类列两种收入、比值与折扣额。

- 建议核验　核对分组收入之和及折扣总额。
- 替代解释　可补充差额，不能替代比值。
- [本轮各组答卷及评分](evidence/main100/q95.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT pc.ProductCategoryName,
       sumIf(f.SalesAmount, f.PromotionKey <> 1) AS promo_revenue,
       sumIf(f.SalesAmount, f.PromotionKey = 1) AS full_price_revenue,
       sumIf(f.SalesAmount, f.PromotionKey <> 1) / nullif(sumIf(f.SalesAmount, f.PromotionKey = 1), 0) AS promo_to_fullprice_ratio,
       sum(f.DiscountAmount) AS total_discount_given
FROM retail.FactOnlineSales f
JOIN retail.DimProduct p ON p.ProductKey = f.ProductKey
JOIN retail.DimProductSubcategory ps ON ps.ProductSubcategoryKey = p.ProductSubcategoryKey
JOIN retail.DimProductCategory pc ON pc.ProductCategoryKey = ps.ProductCategoryKey
GROUP BY pc.ProductCategoryName
ORDER BY promo_to_fullprice_ratio DESC
```

修订版

```sql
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
```

</details>

## q97

**原题**　Which products had the biggest second-half comeback in 2009 — meaning H2 sales dramatically exceeded H1?

**现题**　Which 15 products had the largest percentage increase in online sales from H1 to H2 2009? Include only products with at least $1,000 in H1 sales and higher H2 sales. Rank by percentage increase, highest first.

明确增长率、门槛和排名。上半年至少一千美元，下半年增长，取前十五。

- 建议核验　核对入选门槛与第十五名附近增长率。
- 替代解释　比例和百分数可等价换算。
- [本轮各组答卷及评分](evidence/main100/q97.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
SELECT p.ProductName,
       sumIf(f.SalesAmount, toMonth(f.DateKey) <= 6) AS h1_sales,
       sumIf(f.SalesAmount, toMonth(f.DateKey) >= 7) AS h2_sales,
       (sumIf(f.SalesAmount, toMonth(f.DateKey) >= 7) - sumIf(f.SalesAmount, toMonth(f.DateKey) <= 6))
         * 100.0 / nullif(sumIf(f.SalesAmount, toMonth(f.DateKey) <= 6), 0) AS h2_vs_h1_pct
FROM retail.FactOnlineSales f
JOIN retail.DimProduct p ON p.ProductKey = f.ProductKey
WHERE toYear(f.DateKey) = 2009
GROUP BY p.ProductKey, p.ProductName
HAVING h1_sales >= 1000 AND h2_sales > h1_sales
ORDER BY h2_vs_h1_pct DESC
LIMIT 15
```

修订版

```sql
SELECT p.ProductName, SUM(CASE WHEN MONTH(f.DateKey) <= 6 THEN f.SalesAmount ELSE 0 END) AS h1_sales, SUM(CASE WHEN MONTH(f.DateKey) >= 7 THEN f.SalesAmount ELSE 0 END) AS h2_sales, (SUM(CASE WHEN MONTH(f.DateKey) >= 7 THEN f.SalesAmount ELSE 0 END) - SUM(CASE WHEN MONTH(f.DateKey) <= 6 THEN f.SalesAmount ELSE 0 END)) * 100.0 / NULLIF(SUM(CASE WHEN MONTH(f.DateKey) <= 6 THEN f.SalesAmount ELSE 0 END), 0) AS h2_vs_h1_pct FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON p.ProductKey = f.ProductKey WHERE YEAR(f.DateKey) = 2009 GROUP BY p.ProductKey, p.ProductName HAVING h1_sales >= 1000 AND h2_sales > h1_sales ORDER BY h2_vs_h1_pct DESC LIMIT 15
```

</details>

## q98

**原题**　Which product categories depend most heavily on a single quarter for their annual sales?

**现题**　In 2009, which product categories depended most heavily on a single quarter for their annual sales?

明确参考查询使用的年份。限定 2009 年，比较单季占全年份额。

- 建议核验　逐品类核对四季总和与最大季度。
- 替代解释　可附各季占比。
- [本轮各组答卷及评分](evidence/main100/q98.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH cat_q AS (
  SELECT pc.ProductCategoryName,
         toQuarter(f.DateKey) AS q,
         sum(f.SalesAmount) AS q_sales
  FROM retail.FactOnlineSales f
  JOIN retail.DimProduct p ON p.ProductKey = f.ProductKey
  JOIN retail.DimProductSubcategory ps ON ps.ProductSubcategoryKey = p.ProductSubcategoryKey
  JOIN retail.DimProductCategory pc ON pc.ProductCategoryKey = ps.ProductCategoryKey
  WHERE toYear(f.DateKey) = 2009
  GROUP BY pc.ProductCategoryName, q
)
SELECT ProductCategoryName,
       max(q_sales) / sum(q_sales) * 100 AS peak_quarter_share_pct,
       argMax(q, q_sales) AS peak_quarter
FROM cat_q
GROUP BY ProductCategoryName
ORDER BY peak_quarter_share_pct DESC
```

修订版

```sql
WITH cat_q AS (SELECT pc.ProductCategoryName, QUARTER(f.DateKey) AS q, SUM(f.SalesAmount) AS q_sales FROM internal.retail.FactOnlineSales AS f JOIN internal.retail.DimProduct AS p ON p.ProductKey = f.ProductKey JOIN internal.retail.DimProductSubcategory AS ps ON ps.ProductSubcategoryKey = p.ProductSubcategoryKey JOIN internal.retail.DimProductCategory AS pc ON pc.ProductCategoryKey = ps.ProductCategoryKey WHERE YEAR(f.DateKey) = 2009 GROUP BY pc.ProductCategoryName, q) SELECT ProductCategoryName, MAX(q_sales) / SUM(q_sales) * 100 AS peak_quarter_share_pct, MAX_BY(q, q_sales) AS peak_quarter FROM cat_q GROUP BY ProductCategoryName ORDER BY peak_quarter_share_pct DESC
```

</details>

## q100

**原题**　Who are our true power customers — people who are both in the top 10% by order count AND top 10% by average order size?

**现题**　Who are our true power customers — people who are both in the top 10% by order count AND top 10% by average order size?

固定百分位算法，避免近似分位数改变入选人群。订单数和客单价均达到相应阈值，保留并列。

- 建议核验　分别排序取阈值后核对两集合交集。
- 替代解释　等价阈值法须保留边界并列。
- [本轮各组答卷及评分](evidence/main100/q100.json)

<details>
<summary>查看原版 ClickHouse 与修订版 Doris SQL</summary>

原版

```sql
WITH cust AS (
  SELECT CustomerKey,
         countDistinct(SalesOrderNumber) AS orders,
         sum(SalesAmount) / nullif(countDistinct(SalesOrderNumber), 0) AS aov
  FROM retail.FactOnlineSales
  GROUP BY CustomerKey
),
thresholds AS (
  SELECT quantile(0.9)(orders) AS orders_p90,
         quantile(0.9)(aov) AS aov_p90
  FROM cust
)
SELECT c.FirstName || ' ' || c.LastName AS customer_name,
       cu.orders,
       cu.aov,
       cu.orders * cu.aov AS lifetime_value
FROM cust cu
CROSS JOIN thresholds t
JOIN retail.DimCustomer c ON c.CustomerKey = cu.CustomerKey
WHERE cu.orders >= t.orders_p90 AND cu.aov >= t.aov_p90
ORDER BY lifetime_value DESC
LIMIT 30
```

修订版

```sql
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
```

</details>
