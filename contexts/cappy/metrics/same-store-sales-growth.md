---
name: Same Store Sales Growth
description: Comparable-store year-over-year sales growth.
type: Metric
---

# Definition

### Same-store YoY growth
For "same-store sales growth" or "comparable-store sales": compute ONE scalar % change, restricted to stores that had sales in BOTH compared years.

```sql
WITH years AS (SELECT YEAR(MAX(DateKey)) AS cy FROM internal.retail.FactSales),
     same_stores AS (
       SELECT StoreKey FROM internal.retail.FactSales CROSS JOIN years WHERE YEAR(DateKey) = cy
       INTERSECT
       SELECT StoreKey FROM internal.retail.FactSales CROSS JOIN years WHERE YEAR(DateKey) = cy - 1
     )
SELECT (
  SUM(IF(YEAR(DateKey) = cy, SalesAmount, 0))
  - SUM(IF(YEAR(DateKey) = cy - 1, SalesAmount, 0))
) * 100.0 / NULLIF(SUM(IF(YEAR(DateKey) = cy - 1, SalesAmount, 0)), 0)
FROM internal.retail.FactSales CROSS JOIN years
WHERE StoreKey IN (SELECT StoreKey FROM same_stores)
```

## Tables

- [FactSales](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactSales.md)
