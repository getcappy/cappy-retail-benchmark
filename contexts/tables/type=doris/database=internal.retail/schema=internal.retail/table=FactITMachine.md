---
name: FactITMachine
description: 'FactITMachine: one ITMachine record per row'
type: Doris Table
title: FactITMachine
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.FactITMachine
- unique id: ITMachinekey
- grain: one ITMachine record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 23,283 |
| **Column Count** | 5 |

| Column | Type | Description |
|--------|------|-------------|
| `ITMachinekey` | int |  |
| `MachineKey` | int |  |
| `DateKey` | date |  |
| `CostAmount` | double |  |
| `CostType` | varchar |  |

# Relationships

- [DimMachine](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimMachine.md): this table\'s `MachineKey` references `dim_machine.MachineKey` (**many-to-one**). `FactITMachine` references `DimMachine` through `MachineKey`.
- [DimDate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimDate.md): this table\'s `DateKey` references `dim_date.DateKey` (**many-to-one**). `FactITMachine` references `DimDate` through `DateKey`.
