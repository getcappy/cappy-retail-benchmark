---
name: Gross Margin Percent
description: Gross margin as a share of revenue.
type: Metric
---

# Definition

- **Gross margin %**: `(sum(SalesAmount) - sum(TotalCost)) / nullif(sum(SalesAmount), 0)`.

## Tables

- [FactOnlineSales](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactOnlineSales.md)
