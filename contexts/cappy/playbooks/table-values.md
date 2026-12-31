---
name: Table Values
description: Interpret string-valued flags, date dimensions and field-specific units
  in Contoso.
type: Playbook
---

The dataset uses string enums where you'd expect booleans. Always filter on the string value.

| Column | Values | Use |
|---|---|---|
| `DimEmployee.IsSalesPerson` | `'Yes'` / `'No'` | Filter to `'Yes'` for salespeople. |
| `DimDate.IsWorkDay` | `'WorkDay'` / `'WeekEnd'` | For weekday/weekend splits. |
| `DimDate.IsHoliday` | `'Yes'` / `'No'` | For holiday vs non-holiday. |
| `DimCustomer.Gender` | `'M'` / `'F'` | Single-character. |
| `DimCustomer.MaritalStatus` | `'M'` / `'S'` | M=Married, S=Single. |

## Time dimension helpers

- `DimDate.CalendarYear`, `CalendarMonth`, `CalendarQuarter`, `CalendarMonthLabel` ("January"…), `CalendarQuarterLabel` ("Q1"…)
- `DimDate.IsWorkDay` ("WorkDay"/"WeekEnd"), `IsHoliday` ("Yes"/"No")
- `DimDate.NorthAmericaSeason` (Winter/Spring/Summer/Fall/Back to School/etc.) for season-based splits

## Notes on specific tables

- `DimPromotion.PromotionName` + `PromotionCategory` — for "discount by promotion type", group by category.
- `DimStore.SellingAreaSize` — square footage.
- `DimStore.StoreType` — "Store" vs other categories.
- `DimSalesTerritory.SalesTerritoryCountry` / `SalesTerritoryRegion`.
- `FactITSLA.DownTime` in minutes.
- `DimMachine.MachineType` / `MachineClass` / `Status`.
