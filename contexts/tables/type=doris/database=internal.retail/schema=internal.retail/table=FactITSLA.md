---
name: FactITSLA
description: 'FactITSLA: one ITSLA record per row'
type: Doris Table
title: FactITSLA
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.FactITSLA
- unique id: ITSLAkey
- grain: one ITSLA record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 4,925 |
| **Column Count** | 8 |

| Column | Type | Description |
|--------|------|-------------|
| `ITSLAkey` | int |  |
| `DateKey` | date |  |
| `StoreKey` | int |  |
| `MachineKey` | int |  |
| `OutageKey` | int |  |
| `OutageStartTime` | varchar |  |
| `OutageEndTime` | varchar |  |
| `DownTime` | double |  |

# Relationships

- [DimDate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimDate.md): this table\'s `DateKey` references `dim_date.DateKey` (**many-to-one**). `FactITSLA` references `DimDate` through `DateKey`.
- [DimStore](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimStore.md): this table\'s `StoreKey` references `dim_store.StoreKey` (**many-to-one**). `FactITSLA` references `DimStore` through `StoreKey`.
- [DimMachine](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimMachine.md): this table\'s `MachineKey` references `dim_machine.MachineKey` (**many-to-one**). `FactITSLA` references `DimMachine` through `MachineKey`.
- [DimOutage](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimOutage.md): this table\'s `OutageKey` references `dim_outage.OutageKey` (**many-to-one**). `FactITSLA` references `DimOutage` through `OutageKey`.
