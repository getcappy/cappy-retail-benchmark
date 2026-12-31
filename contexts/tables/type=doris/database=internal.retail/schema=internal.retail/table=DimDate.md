---
name: DimDate
description: 'DimDate: one Date record per row'
type: Doris Table
title: DimDate
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimDate
- unique id: DateKey
- grain: one Date record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 2,556 |
| **Column Count** | 20 |

| Column | Type | Description |
|--------|------|-------------|
| `DateKey` | date |  |
| `CalendarYear` | int |  |
| `CalendarYearLabel` | varchar |  |
| `CalendarHalfYearLabel` | varchar |  |
| `CalendarQuarterLabel` | varchar |  |
| `CalendarMonthLabel` | varchar |  |
| `CalendarWeekLabel` | varchar |  |
| `CalendarDayOfWeekLabel` | varchar |  |
| `FiscalYear` | int |  |
| `FiscalYearLabel` | varchar |  |
| `FiscalHalfYearLabel` | varchar |  |
| `FiscalQuarterLabel` | varchar |  |
| `FiscalMonthLabel` | varchar |  |
| `IsWorkDay` | varchar |  |
| `IsHoliday` | varchar |  |
| `EuropeSeason` | varchar |  |
| `NorthAmericaSeason` | varchar |  |
| `AsiaSeason` | varchar |  |
| `MonthNumber` | int |  |
| `CalendarDayOfWeekNumber` | int |  |

# Relationships

- None inferred from dimension primary-key naming conventions.
