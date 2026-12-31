---
name: DimSalesTerritory
description: 'DimSalesTerritory: one SalesTerritory record per row'
type: Doris Table
title: DimSalesTerritory
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimSalesTerritory
- unique id: SalesTerritoryKey
- grain: one SalesTerritory record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 265 |
| **Column Count** | 10 |

| Column | Type | Description |
|--------|------|-------------|
| `SalesTerritoryKey` | int |  |
| `GeographyKey` | int |  |
| `SalesTerritoryName` | varchar |  |
| `SalesTerritoryRegion` | varchar |  |
| `SalesTerritoryCountry` | varchar |  |
| `SalesTerritoryGroup` | varchar |  |
| `SalesTerritoryLevel` | varchar |  |
| `SalesTerritoryManager` | varchar |  |
| `Status` | varchar |  |
| `EmployeeKey` | double |  |

# Relationships

- [DimGeography](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimGeography.md): this table\'s `GeographyKey` references `dim_geography.GeographyKey` (**many-to-one**). `DimSalesTerritory` references `DimGeography` through `GeographyKey`.
- [DimEmployee](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimEmployee.md): this table\'s `EmployeeKey` references `dim_employee.EmployeeKey` (**many-to-one**). `DimSalesTerritory` references `DimEmployee` through `EmployeeKey`.
