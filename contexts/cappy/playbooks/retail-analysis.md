---
name: Retail Analysis
description: Contoso conventions for totals, entity grouping, time frames, discounts
  and result shapes.
type: Playbook
---

## Agent steering rules (critical — these cause failure if ignored)

1. **"Total X"** with no grouping → return **a single row** aggregate. Do NOT add `GROUP BY year` unless the question says "by year".
2. **"How many unique customers"** → return a SINGLE scalar via `COUNT(DISTINCT CustomerKey)`. Never group by year; customer counts across years don't sum (customers overlap).
3. **"Top N"** → `ORDER BY <metric> DESC LIMIT N`.
4. **Per-customer / per-product / per-store** questions → `GROUP BY <entity>Key` + name columns only. Do **NOT** segment by geography or demographics unless the question explicitly asks for segments.
5. **"Most expensive" / "top by price"** → use `DimProduct.UnitPrice` (catalog), never derive from sales.
6. **"Current inventory / stock levels"** → use MAX(DateKey) pattern, never `sum(OnHandQuantity)` across dates.
7. **"Last quarter" / "previous quarter"** → interpret as **Q4 2009** (the dataset's final quarter). Do NOT use `CURRENT_DATE()` or `ORDER BY DESC LIMIT 1`.
8. **"First purchase" / "new customer cohort"** → use `MIN(DateKey) per CustomerKey`, not `count per quarter` of all customers.
9. **"Classify as Active/AtRisk/Churned"** → use the recency-segment formula above (monthly, not yearly).
10. **"Weekend vs weekday percentage"** → compute the split as a percentage column, not just raw amounts.
11. **"Holidays vs regular days"** → compute **average daily sales** per bucket (day_total = sum per day, then avg across days), not average per transaction.
12. **"By region / country / continent"** for sales → customer geography by default (see Joining to geography above).
13. **"Profit margin"** on products → catalog margin from `DimProduct.UnitPrice`/`UnitCost`, not sales-avg.

## Implicit defaults

| Foreign key / value | Meaning |
|---|---|
| `PromotionKey = 1` | **"No Discount"** — exclude for "discount amount by promotion" questions. |
| `CurrencyKey = 1` | USD (base currency in `FactOnlineSales`). |
| `ScenarioKey = 1` in FactStrategyPlan | Actual |
| `ScenarioKey = 2` in FactStrategyPlan | Budget |
| `ScenarioKey = 3` in FactStrategyPlan | Forecast |
| `AccountKey = 50` in FactStrategyPlan | Sales Amount account. |

[Metric definitions](/metrics/index.md)
