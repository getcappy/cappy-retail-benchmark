---
name: DimEntity
description: 'DimEntity: one Entity record per row'
type: Doris Table
title: DimEntity
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimEntity
- unique id: EntityKey
- grain: one Entity record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 421 |
| **Column Count** | 8 |

| Column | Type | Description |
|--------|------|-------------|
| `EntityKey` | int |  |
| `ParentEntityKey` | double |  |
| `ParentEntityLabel` | varchar |  |
| `EntityName` | varchar |  |
| `EntityDescription` | varchar |  |
| `EntityType` | varchar |  |
| `StartDate` | varchar |  |
| `Status` | varchar |  |

# Relationships

- [DimEntity](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimEntity.md): this table\'s `ParentEntityKey` references `dim_entity.EntityKey` (**many-to-one**). `DimEntity` references `DimEntity` through `ParentEntityKey`.
