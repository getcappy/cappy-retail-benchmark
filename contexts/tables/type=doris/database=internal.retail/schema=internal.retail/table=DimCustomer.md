---
name: DimCustomer
description: 'DimCustomer: one Customer record per row'
type: Doris Table
title: DimCustomer
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimCustomer
- unique id: CustomerKey
- grain: one Customer record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 18,869 |
| **Column Count** | 15 |

| Column | Type | Description |
|--------|------|-------------|
| `RowNum` | int |  |
| `CustomerKey` | int |  |
| `GeographyKey` | int |  |
| `FirstName` | varchar |  |
| `LastName` | varchar |  |
| `BirthDate` | varchar |  |
| `MaritalStatus` | varchar |  |
| `Gender` | varchar |  |
| `YearlyIncome` | double |  |
| `TotalChildren` | double |  |
| `NumberChildrenAtHome` | double |  |
| `Education` | varchar |  |
| `Occupation` | varchar |  |
| `HouseOwnerFlag` | double |  |
| `NumberCarsOwned` | double |  |

# Relationships

- [DimGeography](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimGeography.md): this table\'s `GeographyKey` references `dim_geography.GeographyKey` (**many-to-one**). `DimCustomer` references `DimGeography` through `GeographyKey`.
