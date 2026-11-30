"""Thin, token-efficient wrapper around the ``agent-browser`` CLI.

Only *interactive* snapshots (``snapshot -i``) are parsed and nothing large is
ever returned, so LLM context stays small. Generated scripts import from here:

    from app.browser import ab, snap, find, login, close
"""
from __future__ import annotations

import os
import re
import subprocess
from typing import NamedTuple

from app import config  # noqa: F401  (side effect: loads .env and maps browser env vars)


class Element(NamedTuple):
    """One interactive element from a snapshot."""

    role: str
    name: str
    ref: str  # e.g. "@e3"


def _base(session: str | None) -> list[str]:
    """Build the common CLI prefix (session + optional launch args)."""
    cmd = ["agent-browser", "--session", session or os.getenv("AB_SESSION", "scraper")]
    if os.getenv("AB_ARGS"):  # e.g. "--no-sandbox,--headless=new" for containers
        cmd += ["--args", os.environ["AB_ARGS"]]
    return cmd


def ab(*args: str, session: str | None = None, timeout: int = 60) -> str:
    """Run one agent-browser command and return stdout. Raises RuntimeError on failure."""
    r = subprocess.run(_base(session) + list(args), capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(f"agent-browser {' '.join(args)}: {(r.stderr or r.stdout).strip()}")
    return r.stdout


def snap(session: str | None = None) -> list[Element]:
    """Snapshot interactive elements only and return them as ``Element`` tuples."""
    out = ab("snapshot", "-i", session=session)
    return [Element(m[1], m[2], "@" + m[3]) for m in re.finditer(r'- (\w+) "([^"]*)".*?ref=(e\d+)', out)]


def find(els: list[Element], role: str, *keys: str) -> str | None:
    """Return the ref of the first element with ``role`` whose name contains any of ``keys``."""
    for e in els:
        if e.role == role and (not keys or any(k in e.name.lower() for k in keys)):
            return e.ref
    return None


def login(url: str, user: str, pwd: str, success_text: str | None = None,
          session: str | None = None) -> str:
    """Open ``url``, fill a standard username/password form, submit, and return the landing URL.

    Raises RuntimeError if the form is not recognised (e.g. multi-step login, captcha, 2FA);
    in that case inspect ``snap()`` output and write site-specific steps.
    """
    ab("open", url, session=session)
    els = snap(session)
    u = find(els, "textbox", "user", "email", "login", "id", "phone") or find(els, "textbox")
    p = find(els, "textbox", "pass")
    b = find(els, "button", "log in", "login", "sign in", "submit", "continue")
    if not (u and p and b):
        raise RuntimeError(f"login form not recognised; elements: {els[:12]}")
    ab("fill", u, user, session=session)
    ab("fill", p, pwd, session=session)
    ab("click", b, session=session)
    if success_text:
        ab("wait", "--text", success_text, session=session)
    return ab("get", "url", session=session).strip()


def close(session: str | None = None) -> None:
    """Close the browser session, ignoring errors (safe to call in ``finally``)."""
    try:
        ab("close", session=session, timeout=20)
    except Exception:
        pass
