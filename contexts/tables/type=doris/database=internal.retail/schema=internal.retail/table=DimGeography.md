---
name: DimGeography
description: 'DimGeography: one Geography record per row'
type: Doris Table
title: DimGeography
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimGeography
- unique id: GeographyKey
- grain: one Geography record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 674 |
| **Column Count** | 6 |

| Column | Type | Description |
|--------|------|-------------|
| `GeographyKey` | int |  |
| `GeographyType` | varchar |  |
| `ContinentName` | varchar |  |
| `CityName` | varchar |  |
| `StateProvinceName` | varchar |  |
| `RegionCountryName` | varchar |  |

# Relationships

- None inferred from dimension primary-key naming conventions.
