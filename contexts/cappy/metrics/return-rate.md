---
name: Return Rate
description: Return quantity as a percentage of sales quantity.
type: Metric
---

# Definition

- **Return rate**: `sum(ReturnQuantity) / nullif(sum(SalesQuantity), 0)` — express as percentage in presentation.

## Tables

- [FactOnlineSales](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactOnlineSales.md)
