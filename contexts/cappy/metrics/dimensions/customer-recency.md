---
name: Customer Recency
description: Customer cohort, active years, recency and segment thresholds.
type: Dimension
---

### Customer cohort / recency
Dataset's latest date is **2009-12-31**. Compute against that date, not `CURRENT_DATE()`.

- **First purchase date (cohort)**: `(SELECT MIN(DateKey) FROM internal.retail.FactOnlineSales WHERE CustomerKey = c.CustomerKey)`
- **Years active**: `(SELECT count(distinct YEAR(DateKey)) FROM internal.retail.FactOnlineSales WHERE CustomerKey = c.CustomerKey)` — 1, 2, or 3.
- **Months since last purchase**: `TIMESTAMPDIFF(MONTH, (SELECT MAX(DateKey) FROM internal.retail.FactOnlineSales WHERE CustomerKey = c.CustomerKey), CAST('2009-12-31' AS DATE))`
- **Recency segment**:
  - `<= 6` months → `'Active'`
  - `7..12` months → `'At Risk'`
  - `> 12` months → `'Churned'`

## Tables

- [DimCustomer](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCustomer.md)
- [FactOnlineSales](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactOnlineSales.md)
