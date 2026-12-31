---
name: DimProductSubcategory
description: 'DimProductSubcategory: one ProductSubcategory record per row'
type: Doris Table
title: DimProductSubcategory
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimProductSubcategory
- unique id: ProductSubcategoryKey
- grain: one ProductSubcategory record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 44 |
| **Column Count** | 3 |

| Column | Type | Description |
|--------|------|-------------|
| `ProductSubcategoryKey` | int |  |
| `ProductSubcategoryName` | varchar |  |
| `ProductCategoryKey` | int |  |

# Relationships

- [DimProductCategory](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProductCategory.md): this table\'s `ProductCategoryKey` references `dim_product_category.ProductCategoryKey` (**many-to-one**). `DimProductSubcategory` references `DimProductCategory` through `ProductCategoryKey`.
