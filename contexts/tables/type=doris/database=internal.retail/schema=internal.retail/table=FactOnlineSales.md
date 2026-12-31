---
name: FactOnlineSales
description: 'FactOnlineSales: one online order line per row (SalesOrderNumber + SalesOrderLineNumber)
  — individual transactions, not aggregated'
type: Doris Table
title: FactOnlineSales
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.FactOnlineSales
- unique id: OnlineSalesKey
- grain: one online order line per row (SalesOrderNumber + SalesOrderLineNumber) — individual transactions, not aggregated

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 12,627,608 |
| **Column Count** | 18 |

| Column | Type | Description |
|--------|------|-------------|
| `OnlineSalesKey` | bigint |  |
| `DateKey` | date |  |
| `StoreKey` | int |  |
| `ProductKey` | int |  |
| `PromotionKey` | int |  |
| `CurrencyKey` | int |  |
| `CustomerKey` | int |  |
| `SalesOrderNumber` | varchar |  |
| `SalesOrderLineNumber` | int |  |
| `SalesQuantity` | int |  |
| `SalesAmount` | double |  |
| `ReturnQuantity` | int |  |
| `ReturnAmount` | double |  |
| `DiscountQuantity` | int |  |
| `DiscountAmount` | double |  |
| `TotalCost` | double |  |
| `UnitCost` | double |  |
| `UnitPrice` | double |  |

# Relationships

- [DimDate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimDate.md): this table\'s `DateKey` references `dim_date.DateKey` (**many-to-one**). `FactOnlineSales` references `DimDate` through `DateKey`.
- [DimStore](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimStore.md): this table\'s `StoreKey` references `dim_store.StoreKey` (**many-to-one**). `FactOnlineSales` references `DimStore` through `StoreKey`.
- [DimProduct](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProduct.md): this table\'s `ProductKey` references `dim_product.ProductKey` (**many-to-one**). `FactOnlineSales` references `DimProduct` through `ProductKey`.
- [DimPromotion](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimPromotion.md): this table\'s `PromotionKey` references `dim_promotion.PromotionKey` (**many-to-one**). `FactOnlineSales` references `DimPromotion` through `PromotionKey`.
- [DimCurrency](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCurrency.md): this table\'s `CurrencyKey` references `dim_currency.CurrencyKey` (**many-to-one**). `FactOnlineSales` references `DimCurrency` through `CurrencyKey`.
- [DimCustomer](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCustomer.md): this table\'s `CustomerKey` references `dim_customer.CustomerKey` (**many-to-one**). `FactOnlineSales` references `DimCustomer` through `CustomerKey`.
