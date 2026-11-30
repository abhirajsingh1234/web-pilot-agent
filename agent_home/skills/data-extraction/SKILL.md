---
name: data-extraction
description: Patterns for extracting lists, tables and paginated data after navigating with agent-browser, keeping output small.
---
# Data extraction

- Single value: `ab("get","text","@e7")`.
- List of items: `els = snap()`; filter by `e.role` / `e.name`; slice `[:N]`.
- Table/text blocks: `ab("snapshot","-i","-c")`, then keep only needed lines with Python string/regex ops.
- Pagination: loop `find(snap(),"link","next")` -> `click` -> `wait` (max 5 pages unless asked).
- Save bulk data to a file in the run dir (`open("out.json","w")`) and print only count + first 3 rows.
- Output format: `print(json.dumps({...}))`, <= 1500 chars.
- Respect robots/ToS; no aggressive loops; pause between requests if the site is rate limited.
