---
name: FactSalesQuota
description: 'FactSalesQuota: one SalesQuota record per row'
type: Doris Table
title: FactSalesQuota
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.FactSalesQuota
- unique id: SalesQuotaKey
- grain: one SalesQuota record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 7,465,911 |
| **Column Count** | 10 |

| Column | Type | Description |
|--------|------|-------------|
| `SalesQuotaKey` | int |  |
| `ChannelKey` | int |  |
| `StoreKey` | int |  |
| `ProductKey` | int |  |
| `DateKey` | date |  |
| `CurrencyKey` | int |  |
| `ScenarioKey` | int |  |
| `SalesQuantityQuota` | double |  |
| `SalesAmountQuota` | double |  |
| `GrossMarginQuota` | double |  |

# Relationships

- [DimChannel](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimChannel.md): this table\'s `ChannelKey` references `dim_channel.ChannelKey` (**many-to-one**). `FactSalesQuota` references `DimChannel` through `ChannelKey`.
- [DimStore](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimStore.md): this table\'s `StoreKey` references `dim_store.StoreKey` (**many-to-one**). `FactSalesQuota` references `DimStore` through `StoreKey`.
- [DimProduct](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProduct.md): this table\'s `ProductKey` references `dim_product.ProductKey` (**many-to-one**). `FactSalesQuota` references `DimProduct` through `ProductKey`.
- [DimDate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimDate.md): this table\'s `DateKey` references `dim_date.DateKey` (**many-to-one**). `FactSalesQuota` references `DimDate` through `DateKey`.
- [DimCurrency](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCurrency.md): this table\'s `CurrencyKey` references `dim_currency.CurrencyKey` (**many-to-one**). `FactSalesQuota` references `DimCurrency` through `CurrencyKey`.
- [DimScenario](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimScenario.md): this table\'s `ScenarioKey` references `dim_scenario.ScenarioKey` (**many-to-one**). `FactSalesQuota` references `DimScenario` through `ScenarioKey`.
