"""Central configuration. Everything is read from environment / .env once at import."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AGENT_HOME = PROJECT_ROOT / "agent_home"          # the ONLY dir the agent can read/write via file tools
WORKSPACE = AGENT_HOME / "workspace"              # sandbox runs live here
SKILLS_DIR = AGENT_HOME / "skills"                # skill folders (SKILL.md each)

load_dotenv(PROJECT_ROOT / ".env")

# Map friendly .env names to what agent-browser / app.browser read.
if os.getenv("BROWSER_EXECUTABLE_PATH"):
    os.environ.setdefault("AGENT_BROWSER_EXECUTABLE_PATH", os.environ["BROWSER_EXECUTABLE_PATH"])
if os.getenv("BROWSER_ARGS"):
    os.environ.setdefault("AB_ARGS", os.environ["BROWSER_ARGS"])


def _norm(site: str) -> str:
    """Normalise a site name to an env-var-safe key, e.g. 'Unity Bank' -> 'UNITY_BANK'."""
    return re.sub(r"[^A-Za-z0-9]+", "_", site).strip("_").upper()


@dataclass(frozen=True)
class Settings:
    """Runtime settings (immutable)."""

    model: str = os.getenv("MODEL", "anthropic:claude-sonnet-4-6")
    sandbox_timeout: int = int(os.getenv("SANDBOX_TIMEOUT", "120"))
    max_output_chars: int = int(os.getenv("MAX_OUTPUT_CHARS", "3000"))
    recursion_limit: int = int(os.getenv("RECURSION_LIMIT", "60"))
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    service_api_key: str = os.getenv("SERVICE_API_KEY", "")   # optional header auth for the API

    def credentials(self, site: str) -> tuple[str, str] | None:
        """Return (user, password) for ``site`` from CRED_<SITE>_USER / CRED_<SITE>_PASS, or None."""
        key = _norm(site)
        user, pwd = os.getenv(f"CRED_{key}_USER"), os.getenv(f"CRED_{key}_PASS")
        return (user, pwd) if user and pwd else None

    def credential_sites(self) -> list[str]:
        """List site keys that have BOTH user and password configured (names only, never values)."""
        keys = {m.group(1) for k in os.environ if (m := re.fullmatch(r"CRED_(.+)_USER", k))}
        return sorted(k for k in keys if os.getenv(f"CRED_{k}_PASS"))


settings = Settings()
