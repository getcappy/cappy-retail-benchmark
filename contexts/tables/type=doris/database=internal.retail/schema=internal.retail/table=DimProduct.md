---
name: DimProduct
description: 'DimProduct: one Product record per row'
type: Doris Table
title: DimProduct
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimProduct
- unique id: ProductKey
- grain: one Product record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 2,517 |
| **Column Count** | 22 |

| Column | Type | Description |
|--------|------|-------------|
| `ProductKey` | int |  |
| `ProductName` | varchar |  |
| `ProductDescription` | varchar |  |
| `ProductSubcategoryKey` | double |  |
| `Manufacturer` | varchar |  |
| `BrandName` | varchar |  |
| `ClassID` | double |  |
| `ClassName` | varchar |  |
| `StyleID` | double |  |
| `StyleName` | varchar |  |
| `ColorID` | double |  |
| `ColorName` | varchar |  |
| `Weight` | double |  |
| `WeightUnitMeasureID` | varchar |  |
| `UnitOfMeasureID` | double |  |
| `UnitOfMeasureName` | varchar |  |
| `StockTypeID` | double |  |
| `StockTypeName` | varchar |  |
| `UnitCost` | double |  |
| `UnitPrice` | double |  |
| `AvailableForSaleDate` | varchar |  |
| `Status` | varchar |  |

# Relationships

- [DimProductSubcategory](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProductSubcategory.md): this table\'s `ProductSubcategoryKey` references `dim_product_subcategory.ProductSubcategoryKey` (**many-to-one**). `DimProduct` references `DimProductSubcategory` through `ProductSubcategoryKey`.
