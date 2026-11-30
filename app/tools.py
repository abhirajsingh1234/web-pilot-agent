"""LangChain tools given to the deep agent (besides deepagents' built-in file/todo tools)."""
from __future__ import annotations

import shlex
from contextvars import ContextVar

from langchain_core.tools import tool

from app import browser, sandbox
from app.config import settings

# Browser session id of the current request (isolates parallel API calls).
current_session: ContextVar[str] = ContextVar("current_session", default="scraper")


@tool
def find_site_url(site_name: str) -> str:
    """Find the official URL (and login URL) for a website by its name using web search.

    Args:
        site_name: Real website/company name, e.g. "GitHub" or "Hacker News".
    """
    try:
        from ddgs import DDGS

        hits = DDGS().text(f"{site_name} official site login", max_results=5)
        lines = [f"{h['title'][:70]} | {h['href']}" for h in hits]
        return "\n".join(lines) or "no results; try https://www.<name>.com"
    except Exception as exc:  # network/search failure should not crash the agent
        return f"search failed ({exc}); guess https://www.{site_name.lower().replace(' ', '')}.com and verify with browser_cmd"


@tool
def list_credential_sites() -> str:
    """List site names that have login credentials configured (names only, never secrets)."""
    return ", ".join(settings.credential_sites()) or "none configured"


@tool
def browser_cmd(args: str) -> str:
    """Run ONE agent-browser command for exploration, e.g. 'open https://x.com', 'snapshot -i', 'get title'.

    Prefer 'snapshot -i' (interactive elements only) over screenshots. Output is truncated.

    Args:
        args: The command and arguments, without the 'agent-browser' prefix.
    """
    try:
        out = browser.ab(*shlex.split(args), session=current_session.get())
    except Exception as exc:
        out = f"ERROR: {exc}"
    return sandbox._trim(out, settings.max_output_chars)


@tool
def run_python(code: str, site: str = "") -> str:
    """Run Python code in the sandbox and return exit code, stdout and stderr (truncated).

    The script can ``from app.browser import ab, snap, find, login, close``. If ``site`` has
    configured credentials they are exposed ONLY as env vars SITE_USER and SITE_PASS
    (read with os.environ). Print only compact results (JSON summary), never whole pages.

    Args:
        code: Complete Python script to execute.
        site: Optional site name whose credentials should be injected.
    """
    env, secrets = {"AB_SESSION": current_session.get()}, ()
    creds = settings.credentials(site) if site else None
    if site and not creds:
        return f"no credentials configured for '{site}'. Available: {', '.join(settings.credential_sites()) or 'none'}"
    if creds:
        env.update(SITE_USER=creds[0], SITE_PASS=creds[1])
        secrets = (creds[1],)
    return sandbox.run_code(code, extra_env=env, secrets=secrets).render()


ALL_TOOLS = [find_site_url, list_credential_sites, browser_cmd, run_python]
