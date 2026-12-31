---
name: FactSales
description: 'FactSales: one row per (DateKey, StoreKey, ProductKey, channelKey) —
  daily aggregated sales totals, NOT individual sale records'
type: Doris Table
title: FactSales
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.FactSales
- unique id: SalesKey (row identifier only; does NOT identify a transaction)
- grain: one row per (DateKey, StoreKey, ProductKey, channelKey) — daily aggregated sales totals, NOT individual sale records

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 3,406,089 |
| **Column Count** | 16 |

| Column | Type | Description |
|--------|------|-------------|
| `SalesKey` | bigint |  |
| `DateKey` | date |  |
| `channelKey` | int |  |
| `StoreKey` | int |  |
| `ProductKey` | int |  |
| `PromotionKey` | int |  |
| `CurrencyKey` | int |  |
| `UnitCost` | double |  |
| `UnitPrice` | double |  |
| `SalesQuantity` | int |  |
| `ReturnQuantity` | int |  |
| `ReturnAmount` | double |  |
| `DiscountQuantity` | int |  |
| `DiscountAmount` | double |  |
| `TotalCost` | double |  |
| `SalesAmount` | double |  |

# Relationships

- [DimDate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimDate.md): this table\'s `DateKey` references `dim_date.DateKey` (**many-to-one**). `FactSales` references `DimDate` through `DateKey`.
- [DimChannel](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimChannel.md): this table\'s `channelKey` references `dim_channel.ChannelKey` (**many-to-one**). `FactSales` references `DimChannel` through `channelKey`.
- [DimStore](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimStore.md): this table\'s `StoreKey` references `dim_store.StoreKey` (**many-to-one**). `FactSales` references `DimStore` through `StoreKey`.
- [DimProduct](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProduct.md): this table\'s `ProductKey` references `dim_product.ProductKey` (**many-to-one**). `FactSales` references `DimProduct` through `ProductKey`.
- [DimPromotion](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimPromotion.md): this table\'s `PromotionKey` references `dim_promotion.PromotionKey` (**many-to-one**). `FactSales` references `DimPromotion` through `PromotionKey`.
- [DimCurrency](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCurrency.md): this table\'s `CurrencyKey` references `dim_currency.CurrencyKey` (**many-to-one**). `FactSales` references `DimCurrency` through `CurrencyKey`.
