---
name: Catalog Margin
description: Catalog product profit margin percentage.
type: Metric
---

# Definition

- **Profit margin %** (catalog): `(UnitPrice - UnitCost) * 100.0 / nullif(UnitPrice, 0)`.
- Never derive unit price from `sum(SalesAmount)/sum(SalesQuantity)` — that's avg-realized price and differs from list.

## Tables

- [DimProduct](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProduct.md)
