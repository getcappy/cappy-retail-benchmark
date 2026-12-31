---
name: DimEmployee
description: 'DimEmployee: one Employee record per row'
type: Doris Table
title: DimEmployee
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimEmployee
- unique id: EmployeeKey
- grain: one Employee record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 293 |
| **Column Count** | 21 |

| Column | Type | Description |
|--------|------|-------------|
| `EmployeeKey` | int |  |
| `ParentEmployeeKey` | double |  |
| `FirstName` | varchar |  |
| `LastName` | varchar |  |
| `Title` | varchar |  |
| `HireDate` | varchar |  |
| `BirthDate` | varchar |  |
| `EmailAddress` | varchar |  |
| `Phone` | varchar |  |
| `EmergencyContactName` | varchar |  |
| `EmergencyContactPhone` | varchar |  |
| `Gender` | varchar |  |
| `PayFrequency` | varchar |  |
| `BaseRate` | double |  |
| `VacationHours` | double |  |
| `DepartmentName` | varchar |  |
| `StartDate` | varchar |  |
| `Status` | varchar |  |
| `SalaryStatus` | varchar |  |
| `IsSalesPerson` | varchar |  |
| `IsMarried` | varchar |  |

# Relationships

- [DimEmployee](/tables/type=doris/database=internal.retail/schema=internal.retail/table=DimEmployee.md): this table\'s `ParentEmployeeKey` references `dim_employee.EmployeeKey` (**many-to-one**). `DimEmployee` references `DimEmployee` through `ParentEmployeeKey`.
