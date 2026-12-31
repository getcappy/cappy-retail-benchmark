---
name: DimPromotion
description: 'DimPromotion: one Promotion record per row'
type: Doris Table
title: DimPromotion
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimPromotion
- unique id: PromotionKey
- grain: one Promotion record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 28 |
| **Column Count** | 5 |

| Column | Type | Description |
|--------|------|-------------|
| `PromotionKey` | int |  |
| `PromotionName` | varchar |  |
| `DiscountPercent` | double |  |
| `PromotionType` | varchar |  |
| `PromotionCategory` | varchar |  |

# Relationships

- None inferred from dimension primary-key naming conventions.
