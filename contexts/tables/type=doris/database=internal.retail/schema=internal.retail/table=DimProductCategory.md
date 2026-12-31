---
name: DimProductCategory
description: 'DimProductCategory: one ProductCategory record per row'
type: Doris Table
title: DimProductCategory
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimProductCategory
- unique id: ProductCategoryKey
- grain: one ProductCategory record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 8 |
| **Column Count** | 2 |

| Column | Type | Description |
|--------|------|-------------|
| `ProductCategoryKey` | int |  |
| `ProductCategoryName` | varchar |  |

# Relationships

- None inferred from dimension primary-key naming conventions.
