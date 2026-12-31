---
name: FactInventory
description: 'FactInventory: one Inventory record per row'
type: Doris Table
title: FactInventory
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.FactInventory
- unique id: InventoryKey
- grain: one Inventory record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 8,013,099 |
| **Column Count** | 13 |

| Column | Type | Description |
|--------|------|-------------|
| `InventoryKey` | int |  |
| `DateKey` | date |  |
| `StoreKey` | int |  |
| `ProductKey` | int |  |
| `CurrencyKey` | int |  |
| `OnHandQuantity` | int |  |
| `OnOrderQuantity` | int |  |
| `SafetyStockQuantity` | int |  |
| `UnitCost` | double |  |
| `DaysInStock` | double |  |
| `MinDayInStock` | double |  |
| `MaxDayInStock` | double |  |
| `Aging` | double |  |

# Relationships

- [DimDate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimDate.md): this table\'s `DateKey` references `dim_date.DateKey` (**many-to-one**). `FactInventory` references `DimDate` through `DateKey`.
- [DimStore](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimStore.md): this table\'s `StoreKey` references `dim_store.StoreKey` (**many-to-one**). `FactInventory` references `DimStore` through `StoreKey`.
- [DimProduct](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProduct.md): this table\'s `ProductKey` references `dim_product.ProductKey` (**many-to-one**). `FactInventory` references `DimProduct` through `ProductKey`.
- [DimCurrency](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCurrency.md): this table\'s `CurrencyKey` references `dim_currency.CurrencyKey` (**many-to-one**). `FactInventory` references `DimCurrency` through `CurrencyKey`.
