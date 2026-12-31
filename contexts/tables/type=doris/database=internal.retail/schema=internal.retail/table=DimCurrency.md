---
name: DimCurrency
description: 'DimCurrency: one Currency record per row'
type: Doris Table
title: DimCurrency
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimCurrency
- unique id: CurrencyKey
- grain: one Currency record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 28 |
| **Column Count** | 3 |

| Column | Type | Description |
|--------|------|-------------|
| `CurrencyKey` | int |  |
| `CurrencyName` | varchar |  |
| `CurrencyDescription` | varchar |  |

# Relationships

- None inferred from dimension primary-key naming conventions.
