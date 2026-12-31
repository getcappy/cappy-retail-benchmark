---
name: Relationships
description: Follow hierarchy and geography paths for product, employee, entity, account
  and location analysis.
type: Playbook
---

## Hierarchies

- **Product**: `DimProduct.ProductSubcategoryKey` → `DimProductSubcategory.ProductCategoryKey` → `DimProductCategory.ProductCategoryName`
- **Employee**: self-join on `DimEmployee.ParentEmployeeKey` (manager → direct report)
- **Entity**: recursive self-join on `DimEntity.ParentEntityKey` (organizational roll-up; terminate when ParentEntityKey IS NULL)
- **Account**: self-join on `DimAccount.ParentAccountKey`
- **Geography**: `DimGeography.CityName` → `StateProvinceName` → `RegionCountryName` → `ContinentName`

## Joining to geography

For "sales by region / country / continent":
- Default: **customer geography** — `FactOnlineSales.CustomerKey` → `DimCustomer.GeographyKey` → `DimGeography`
- Only use **store geography** (`FactOnlineSales.StoreKey` → `DimStore.GeographyKey`) when the question says "store location" explicitly.

## Tables

- [DimEntity](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimEntity.md)
- [DimProduct](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProduct.md)
- [DimGeography](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimGeography.md)
- [DimAccount](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimAccount.md)
