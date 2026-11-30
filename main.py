"""Entry point.

    python main.py                 # start the FastAPI server
    python main.py ask "prompt"    # run the agent once from the CLI (no server)
"""
from __future__ import annotations

import asyncio
import sys

import uvicorn

from app.config import settings


def serve() -> None:
    """Start uvicorn with the FastAPI app."""
    uvicorn.run("app.api:app", host=settings.host, port=settings.port)


def ask(prompt: str) -> None:
    """Run one prompt through the agent and print the result."""
    from app.agent import build_agent, run_agent

    print(asyncio.run(run_agent(build_agent(), prompt)))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "ask":
        ask(" ".join(sys.argv[2:]))
    else:
        serve()
