---
name: Average Order Value
description: Average order value based on distinct order numbers.
type: Metric
---

# Definition

- **Average order value**: `sum(SalesAmount) / nullif(COUNT(DISTINCT SalesOrderNumber), 0)`.

## Tables

- [FactOnlineSales](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactOnlineSales.md)
