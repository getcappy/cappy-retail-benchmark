---
name: DimAccount
description: 'DimAccount: one Account record per row'
type: Doris Table
title: DimAccount
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimAccount
- unique id: AccountKey
- grain: one Account record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 24 |
| **Column Count** | 6 |

| Column | Type | Description |
|--------|------|-------------|
| `AccountKey` | int |  |
| `ParentAccountKey` | double |  |
| `AccountName` | varchar |  |
| `AccountDescription` | varchar |  |
| `AccountType` | varchar |  |
| `ValueType` | varchar |  |

# Relationships

- [DimAccount](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimAccount.md): this table\'s `ParentAccountKey` references `dim_account.AccountKey` (**many-to-one**). `DimAccount` references `DimAccount` through `ParentAccountKey`.
