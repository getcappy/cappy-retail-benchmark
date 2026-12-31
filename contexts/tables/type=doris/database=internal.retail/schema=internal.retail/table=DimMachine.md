---
name: DimMachine
description: 'DimMachine: one Machine record per row'
type: Doris Table
title: DimMachine
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimMachine
- unique id: MachineKey
- grain: one Machine record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 7,816 |
| **Column Count** | 14 |

| Column | Type | Description |
|--------|------|-------------|
| `MachineKey` | int |  |
| `StoreKey` | int |  |
| `MachineType` | varchar |  |
| `MachineName` | varchar |  |
| `MachineDescription` | varchar |  |
| `VendorName` | varchar |  |
| `MachineOS` | varchar |  |
| `MachineSource` | varchar |  |
| `MachineHardware` | varchar |  |
| `MachineSoftware` | varchar |  |
| `Status` | varchar |  |
| `ServiceStartDate` | varchar |  |
| `DecommissionDate` | varchar |  |
| `LastModifiedDate` | varchar |  |

# Relationships

- [DimStore](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimStore.md): this table\'s `StoreKey` references `dim_store.StoreKey` (**many-to-one**). `DimMachine` references `DimStore` through `StoreKey`.
