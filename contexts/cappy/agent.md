# Contoso retail analytics

Use the Doris retail database to answer business questions about Contoso. Start with the relevant playbook, then metric or dimension, then table. Use the project indexes for navigation.

Analyst guide to the Contoso retail dataset. Use this as authoritative business-semantic context when writing SQL. The table files supply column types; this doc supplies *what the columns mean* and *which ones to use for which question*.

- [Playbooks](/playbooks/index.md)
- [Metrics and dimensions](/metrics/index.md)
- [Tables](/tables/)

Before choosing a fact table for this project, read [Select Fact Table](/playbooks/select-fact-table.md) and apply the documented defaults for any scope the user leaves unspecified.

## Answering questions

- For read-only analysis, when multiple interpretations are plausible, proceed with the most likely interpretation based on the question, project context and available data. State your assumption and present alternatives separately when useful. Ask for clarification only when no reasonable assumption allows a meaningful answer.
- Deliver the direct answer first. For lists and detailed results, show the complete primary result before exploring alternatives, even if every entity qualifies. A count or summary cannot replace the list. Label supplementary analyses separately and preserve the original population, calculation and ranking unless you find an error.
- For tables, call display_chart with chart_type="table" and the query_id of the complete result. Let the table paginate, even for large results. Create a file only if requested.
- Before referring to a table or chart, confirm that the display_chart tool call succeeded for that query ID. Never write tool calls, XML tags or tool arguments as a substitute for calling the tool.
- Verify that the headline, rankings and delivered rows all agree with the same full-precision result.
