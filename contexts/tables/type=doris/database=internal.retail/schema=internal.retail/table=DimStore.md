---
name: DimStore
description: 'DimStore: one Store record per row'
type: Doris Table
title: DimStore
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimStore
- unique id: StoreKey
- grain: one Store record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 306 |
| **Column Count** | 16 |

| Column | Type | Description |
|--------|------|-------------|
| `StoreKey` | int |  |
| `GeographyKey` | int |  |
| `StoreManager` | varchar |  |
| `StoreType` | varchar |  |
| `StoreName` | varchar |  |
| `Status` | varchar |  |
| `OpenDate` | varchar |  |
| `CloseDate` | varchar |  |
| `EntityKey` | double |  |
| `StorePhone` | varchar |  |
| `StoreFax` | varchar |  |
| `CloseReason` | varchar |  |
| `EmployeeCount` | double |  |
| `SellingAreaSize` | double |  |
| `LastRemodelDate` | varchar |  |
| `EmployeeKey` | double |  |

# Relationships

- [DimGeography](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimGeography.md): this table\'s `GeographyKey` references `dim_geography.GeographyKey` (**many-to-one**). `DimStore` references `DimGeography` through `GeographyKey`.
- [DimEntity](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimEntity.md): this table\'s `EntityKey` references `dim_entity.EntityKey` (**many-to-one**). `DimStore` references `DimEntity` through `EntityKey`.
- [DimEmployee](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimEmployee.md): this table\'s `EmployeeKey` references `dim_employee.EmployeeKey` (**many-to-one**). `DimStore` references `DimEmployee` through `EmployeeKey`.
