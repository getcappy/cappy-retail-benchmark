---
name: Inventory Turnover
description: Cost of goods sold relative to average inventory value.
type: Metric
---

# Definition

### Inventory turnover
Standard retail formula: `COGS / average inventory value` over the period.
- COGS = `sum(TotalCost)` from the sales fact joined by (DateKey, ProductKey, StoreKey).
- Avg inventory value = `avg(OnHandQuantity * UnitCost)` on `FactInventory` joined to `DimProduct.UnitCost`.
- Higher turnover = faster-moving stock.

## Tables

- [FactInventory](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactInventory.md)
