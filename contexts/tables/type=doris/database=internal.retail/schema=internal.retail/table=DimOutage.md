---
name: DimOutage
description: 'DimOutage: one Outage record per row'
type: Doris Table
title: DimOutage
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimOutage
- unique id: OutageKey
- grain: one Outage record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 303 |
| **Column Count** | 5 |

| Column | Type | Description |
|--------|------|-------------|
| `OutageKey` | int |  |
| `OutageName` | varchar |  |
| `OutageType` | varchar |  |
| `OutageTypeDescription` | varchar |  |
| `OutageSubType` | varchar |  |

# Relationships

- None inferred from dimension primary-key naming conventions.
