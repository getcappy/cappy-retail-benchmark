---
name: DimScenario
description: 'DimScenario: one Scenario record per row'
type: Doris Table
title: DimScenario
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimScenario
- unique id: ScenarioKey
- grain: one Scenario record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 3 |
| **Column Count** | 2 |

| Column | Type | Description |
|--------|------|-------------|
| `ScenarioKey` | int |  |
| `ScenarioName` | varchar |  |

# Relationships

- None inferred from dimension primary-key naming conventions.
