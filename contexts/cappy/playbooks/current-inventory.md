---
name: Current Inventory
description: Find the most recent on-hand and safety-stock snapshots for store and
  product pairs.
type: Playbook
---

## Snapshot caveat — FactInventory

`FactInventory` contains daily snapshots per (product, store). Summing `OnHandQuantity` across dates is meaningless.

For "current inventory", "products below safety stock", "stock levels":
```sql
WITH latest AS (
  SELECT StoreKey, ProductKey, MAX(DateKey) AS max_date
  FROM internal.retail.FactInventory
  GROUP BY StoreKey, ProductKey
)
SELECT ...
FROM internal.retail.FactInventory i
JOIN latest ON i.StoreKey = latest.StoreKey
           AND i.ProductKey = latest.ProductKey
           AND i.DateKey = latest.max_date
```


## Tables

- [FactInventory](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactInventory.md)
- [DimProduct](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProduct.md)
- [DimStore](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimStore.md)
