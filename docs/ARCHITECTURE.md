# Architecture
1. **API** (`app/api.py`) receives `{prompt}`; optional `X-API-Key` auth.
2. **Agent** (`app/agent.py`) = `create_deep_agent(model, tools, system_prompt, skills=["/skills/"], backend=FilesystemBackend(agent_home))`.
   deepagents adds planning (`write_todos`), file tools (`ls/read_file/write_file/edit_file`) and sub-agents.
3. **Tools** (`app/tools.py`): `find_site_url` (DuckDuckGo via `ddgs`, no key), `list_credential_sites`,
   `browser_cmd` (one agent-browser command), `run_python` (sandbox).
4. **Browser layer** (`app/browser.py`) shells out to `agent-browser --session <req-id> ...`; one session per request.
5. **Result**: final assistant message + list of tools called + request id.

Model: `MODEL` env (`provider:model`, default `anthropic:claude-sonnet-4-6`) via `init_chat_model`.
Concurrency: a `ContextVar` carries the per-request browser session into tools.
