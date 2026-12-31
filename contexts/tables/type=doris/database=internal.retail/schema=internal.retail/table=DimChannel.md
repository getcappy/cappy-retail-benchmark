---
name: DimChannel
description: 'DimChannel: one Channel record per row'
type: Doris Table
title: DimChannel
database: retail
schema: retail
tags:
- contoso
- retail
---

# Description

- source: retail.DimChannel
- unique id: ChannelKey
- grain: one Channel record per row

# Table Schema

| Property | Value |
|----------|-------|
| **Row Count** | 4 |
| **Column Count** | 3 |

| Column | Type | Description |
|--------|------|-------------|
| `ChannelKey` | int |  |
| `ChannelName` | varchar |  |
| `ChannelDescription` | varchar |  |

# Relationships

- None inferred from dimension primary-key naming conventions.
