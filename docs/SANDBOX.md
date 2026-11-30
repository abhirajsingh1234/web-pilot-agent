# Sandbox
Generated code runs via `app/sandbox.py::run_code`:
1. **Pattern guard** blocks `subprocess`, `socket`, `ctypes`, `os.system/remove/...`, `shutil.rmtree`, `eval/exec`, `__import__`, `.env`, `/etc/`. Heuristic only.
2. **Isolated run dir** `agent_home/workspace/runs/<id>/` (cwd) - script saved as `main.py` for audit.
3. **Scrubbed env**: only PATH/HOME/LANG/browser vars + `SITE_USER`/`SITE_PASS` for the requested site. LLM API keys never reach generated code.
4. **Wall-clock timeout** (`SANDBOX_TIMEOUT`, default 120 s) with process-group kill (exit 124).
5. **Output truncation + password redaction** before anything returns to the LLM.
6. Agent file tools are rooted at `agent_home/` so `.env` and source code are not readable via them.

Honest limits: this is process-level isolation, not a security boundary (generated code can still use the
network via the browser and write inside the run dir). For untrusted prompts run the service in Docker
(`Dockerfile`, non-root user) and/or add network egress rules.
Credentials: `.env` only; keep `.env` out of git; use dedicated low-privilege accounts.
