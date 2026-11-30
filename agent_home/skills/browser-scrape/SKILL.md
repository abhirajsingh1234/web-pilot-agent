---
name: browser-scrape
description: Core loop for driving a website with agent-browser and writing scraping scripts with app.browser helpers. Read first for any web task.
---
# Browser scraping (token-efficient)

## Loop
1. `open <url>` -> `snapshot -i` (interactive elements only, refs like @e3). No screenshots.
2. Act: `fill @e3 "x"`, `click @e5`, `press Enter`, `select @e4 "opt"`.
3. After navigation refs are invalid: `wait --text "<expected>"`, then `snapshot -i` again.
4. Read data: `get text @eN`, `get title`, `get url`, `snapshot -i -c` (compact).

## Script template (use with run_python)
```python
import json
from app.browser import ab, snap, find, close
ab("open", "https://example.com")
els = snap()
result = {"title": ab("get", "title").strip(), "links": [e.name for e in els if e.role == "link"][:10]}
print(json.dumps(result))   # compact output only
close()
```
Helpers: `ab(*args)`, `snap()` -> [Element(role,name,ref)], `find(els, role, *name_keywords)` -> ref, `login(...)`, `close()`.

## Rules
- Print only small JSON summaries. Never print full snapshots/pages.
- Re-snapshot once on failure, adapt, retry (max 3).
- Scripts must not use subprocess/socket/eval (sandbox blocks them).
