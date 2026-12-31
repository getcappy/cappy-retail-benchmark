---
name: FactExchangeRate
description: 'FactExchangeRate: one ExchangeRate record per row'
type: Doris Table
title: FactExchangeRate
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.FactExchangeRate
- unique id: ExchangeRateKey
- grain: one ExchangeRate record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 773 |
| **Column Count** | 5 |

| Column | Type | Description |
|--------|------|-------------|
| `ExchangeRateKey` | int |  |
| `CurrencyKey` | int |  |
| `DateKey` | date |  |
| `AverageRate` | double |  |
| `EndOfDayRate` | double |  |

# Relationships

- [DimCurrency](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCurrency.md): this table\'s `CurrencyKey` references `dim_currency.CurrencyKey` (**many-to-one**). `FactExchangeRate` references `DimCurrency` through `CurrencyKey`.
- [DimDate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimDate.md): this table\'s `DateKey` references `dim_date.DateKey` (**many-to-one**). `FactExchangeRate` references `DimDate` through `DateKey`.
