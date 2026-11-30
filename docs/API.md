# API
`GET /health` -> `{"status":"ok","model":"..."}`

`POST /scrape`  (header `X-API-Key` only if `SERVICE_API_KEY` is set)
```json
{"prompt": "Log in to GitHub and list my first 5 repositories"}
```
Response:
```json
{"request_id": "ab12cd34ef", "answer": "...", "tool_calls": ["find_site_url","browser_cmd","run_python"]}
```
Errors: 401 bad key, 500 agent error (e.g. missing/invalid LLM key). Interactive docs at `/docs`.
Calls are synchronous and can take 30-300 s; use a long client timeout.
