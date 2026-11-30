# agent-browser Scraping Agent

Give a prompt with **real website names** ("log in to GitHub and list my repos"). A LangChain
**deepagents** agent finds the URL online, explores the page with [agent-browser](https://github.com/vercel-labs/agent-browser)
(accessibility-tree snapshots, very token-efficient), **writes its own Python**, runs it in a **sandbox**,
and returns the result through a **FastAPI** endpoint.

```
client -> FastAPI /scrape -> deep agent (LLM) -> tools: find_site_url | browser_cmd | run_python
                                   |                                          |
                         skills (SKILL.md files)                  sandbox -> app.browser -> agent-browser -> Chrome
```

## Quick start
See `SETUP.txt` and `RUN.txt`. Only the API key in `.env` needs changing.

## Layout
| Path | Purpose |
|---|---|
| `main.py` | Entry: server (`python main.py`) or CLI (`python main.py ask "..."`) |
| `app/config.py` | Settings, `.env` loading, credential lookup |
| `app/browser.py` | agent-browser wrapper: `ab`, `snap`, `find`, `login`, `close` |
| `app/sandbox.py` | Sandboxed execution of generated code |
| `app/tools.py` | Agent tools |
| `app/agent.py` | deepagents agent + `run_agent` |
| `app/api.py` | FastAPI app |
| `agent_home/skills/` | Skill files the agent reads (how to write code per scenario) |
| `agent_home/workspace/` | Sandbox run dirs (agent file tools are confined to `agent_home/`) |
| `samples/` | Runnable examples + local demo site |
| `tests/` | Tests incl. full API run with a scripted model (no API key needed) |
| `docs/` | ARCHITECTURE, SANDBOX, API, SKILLS |

## Token efficiency
`snapshot -i` only; no screenshots; tool output truncated (`MAX_OUTPUT_CHARS`); skills loaded on demand
(deepagents progressive disclosure); scripts print compact JSON only.

## Status / limits
- Verified: sandbox, browser login (local demo + real GitHub login-form detection), samples, API wiring with a
  scripted model, live server start.
- NOT verified here: real LLM runs (no API key in the authoring environment) and Docker build.
- Not for captchas/2FA (agent stops and reports). Respect each site's Terms of Service.
