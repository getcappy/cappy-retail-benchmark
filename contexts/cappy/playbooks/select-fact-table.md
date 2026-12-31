---
name: Select Fact Table
description: Select the sales, inventory, planning, downtime or exchange-rate fact
  for an analysis.
type: Playbook
---

## Fact tables — pick the right one

| Question contains | Use table | Reason |
|---|---|---|
| "online", unqualified "sales"/"orders"/"returns"/"discount"/"revenue" | `internal.retail.FactOnlineSales` | **DEFAULT for any sales question.** Online-channel only. |
| "all channels", "in-store", "across channels", "store vs online" | `internal.retail.FactSales` | Multi-channel (in-store + online + catalog + reseller). |
| Current inventory, stock levels, on-hand, safety stock | `internal.retail.FactInventory` | **SNAPSHOT data** — see caveat below. |
| Budget vs actual, forecast, plan, scenario comparison | `internal.retail.FactStrategyPlan` | Uses `ScenarioKey` (1=Actual, 2=Budget, 3=Forecast) and `AccountKey` (filter for the relevant account). |
| IT outages, downtime, SLA | `internal.retail.FactITSLA` | Joins to `DimMachine` and `DimOutage`. |
| Exchange rates, FX | `internal.retail.FactExchangeRate` | **Note:** `CurrencyKey` here is the TARGET currency key. `FactOnlineSales` is all USD (`CurrencyKey=1`). |

### Sales-table convention (critical)

Unqualified questions like *"show total sales"*, *"sales by category"*, *"quarterly sales"*, *"return rate"*, *"customer purchases"* default to **`FactOnlineSales`**, not `FactSales`. `FactSales` is reserved for explicit all-channel / in-store / cross-channel comparisons.

## Tables

- [FactOnlineSales](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactOnlineSales.md)
- [FactSales](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactSales.md)
- [FactInventory](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactInventory.md)
- [FactStrategyPlan](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactStrategyPlan.md)
- [FactITSLA](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactITSLA.md)
- [FactExchangeRate](/tables/type=doris/database=internal.retail/schema=internal.retail/table=FactExchangeRate.md)
