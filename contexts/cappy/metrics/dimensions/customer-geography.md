---
name: Customer Geography
description: Choose customer or store geography when slicing sales by region.
type: Dimension
---

## Joining to geography

For "sales by region / country / continent":
- Default: **customer geography** — `FactOnlineSales.CustomerKey` → `DimCustomer.GeographyKey` → `DimGeography`
- Only use **store geography** (`FactOnlineSales.StoreKey` → `DimStore.GeographyKey`) when the question says "store location" explicitly.

## Tables

- [DimCustomer](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCustomer.md)
- [DimStore](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimStore.md)
- [DimGeography](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimGeography.md)
