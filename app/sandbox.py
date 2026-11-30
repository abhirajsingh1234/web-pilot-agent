"""Sandboxed execution of agent-generated Python.

Layers (see docs/SANDBOX.md): static pattern guard -> isolated working dir per run ->
scrubbed environment (no API keys) -> wall-clock timeout with process-group kill ->
output truncation. For hard isolation run the whole service in Docker (see Dockerfile).
"""
from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import uuid
from dataclasses import dataclass

from app.config import PROJECT_ROOT, WORKSPACE, settings

# Heuristic deny-list (defence in depth, NOT a security boundary).
BLOCKED = [
    r"\bsubprocess\b", r"\bsocket\b", r"\bctypes\b", r"\bos\.(system|popen|remove|rmdir|unlink)\b",
    r"\bshutil\.rmtree\b", r"__import__", r"\.env\b", r"/etc/", r"\bexec\s*\(", r"\beval\s*\(",
]
# Only these env vars reach generated code.
PASS_ENV = ("PATH", "HOME", "LANG", "AGENT_BROWSER_EXECUTABLE_PATH", "AB_ARGS", "AB_SESSION")


@dataclass
class RunResult:
    """Outcome of one sandbox run."""

    exit_code: int
    stdout: str
    stderr: str
    run_dir: str

    def render(self) -> str:
        """Compact text form returned to the LLM."""
        return f"exit={self.exit_code}\nstdout:\n{self.stdout}\nstderr:\n{self.stderr}".strip()


def guard(code: str) -> str | None:
    """Return a human-readable reason if ``code`` matches a blocked pattern, else None."""
    for pat in BLOCKED:
        if re.search(pat, code):
            return f"blocked by sandbox policy (pattern: {pat}). Use app.browser helpers instead."
    return None


def _trim(text: str, limit: int) -> str:
    """Keep head and tail of long output so the LLM sees both start and error at the end."""
    if len(text) <= limit:
        return text
    half = limit // 2
    return f"{text[:half]}\n...[truncated {len(text) - limit} chars]...\n{text[-half:]}"


def run_code(code: str, extra_env: dict[str, str] | None = None, timeout: int | None = None,
             secrets: tuple[str, ...] = ()) -> RunResult:
    """Execute ``code`` in a fresh run directory and return a (redacted, truncated) ``RunResult``."""
    reason = guard(code)
    run_dir = WORKSPACE / "runs" / uuid.uuid4().hex[:8]
    if reason:
        return RunResult(2, "", reason, str(run_dir))
    run_dir.mkdir(parents=True, exist_ok=True)
    script = run_dir / "main.py"
    script.write_text(code, encoding="utf-8")

    env = {k: os.environ[k] for k in PASS_ENV if k in os.environ}
    env.update({"PYTHONPATH": str(PROJECT_ROOT), "PYTHONUNBUFFERED": "1", **(extra_env or {})})
    proc = subprocess.Popen([sys.executable, str(script)], cwd=run_dir, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        out, err = proc.communicate(timeout=timeout or settings.sandbox_timeout)
        rc = proc.returncode
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        out, err = proc.communicate()
        rc, err = 124, (err or "") + "\nTIMEOUT: run exceeded the sandbox time limit."
    for s in filter(None, secrets):          # never leak credentials back to the LLM
        out, err = out.replace(s, "***"), err.replace(s, "***")
    lim = settings.max_output_chars
    return RunResult(rc, _trim(out, lim), _trim(err, lim), str(run_dir))
