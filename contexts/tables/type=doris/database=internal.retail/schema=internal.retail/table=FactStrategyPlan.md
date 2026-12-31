---
name: FactStrategyPlan
description: 'FactStrategyPlan: one StrategyPlan record per row'
type: Doris Table
title: FactStrategyPlan
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.FactStrategyPlan
- unique id: StrategyPlanKey
- grain: one StrategyPlan record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 2,750,628 |
| **Column Count** | 8 |

| Column | Type | Description |
|--------|------|-------------|
| `StrategyPlanKey` | int |  |
| `DateKey` | date |  |
| `EntityKey` | int |  |
| `ScenarioKey` | int |  |
| `AccountKey` | int |  |
| `CurrencyKey` | int |  |
| `ProductCategoryKey` | int |  |
| `Amount` | double |  |

# Relationships

- [DimDate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimDate.md): this table\'s `DateKey` references `dim_date.DateKey` (**many-to-one**). `FactStrategyPlan` references `DimDate` through `DateKey`.
- [DimEntity](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimEntity.md): this table\'s `EntityKey` references `dim_entity.EntityKey` (**many-to-one**). `FactStrategyPlan` references `DimEntity` through `EntityKey`.
- [DimScenario](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimScenario.md): this table\'s `ScenarioKey` references `dim_scenario.ScenarioKey` (**many-to-one**). `FactStrategyPlan` references `DimScenario` through `ScenarioKey`.
- [DimAccount](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimAccount.md): this table\'s `AccountKey` references `dim_account.AccountKey` (**many-to-one**). `FactStrategyPlan` references `DimAccount` through `AccountKey`.
- [DimCurrency](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimCurrency.md): this table\'s `CurrencyKey` references `dim_currency.CurrencyKey` (**many-to-one**). `FactStrategyPlan` references `DimCurrency` through `CurrencyKey`.
- [DimProductCategory](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimProductCategory.md): this table\'s `ProductCategoryKey` references `dim_product_category.ProductCategoryKey` (**many-to-one**). `FactStrategyPlan` references `DimProductCategory` through `ProductCategoryKey`.
