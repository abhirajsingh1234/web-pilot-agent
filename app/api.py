"""FastAPI service exposing the agent. Run via ``python main.py`` or uvicorn."""
from __future__ import annotations

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app.agent import build_agent, run_agent
from app.config import settings

app = FastAPI(title="agent-browser scraping agent", version="1.0.0")
_agent = None  # built lazily so /health works before an API key is set


class ScrapeRequest(BaseModel):
    """Request body: free-text prompt containing real website names and the goal."""

    prompt: str = Field(..., examples=["Log in to GitHub and list my first 5 repositories"])


class ScrapeResponse(BaseModel):
    """Agent result."""

    request_id: str
    answer: str
    tool_calls: list[str]


def get_agent():
    """Return the singleton agent, building it on first use (override in tests)."""
    global _agent
    if _agent is None:
        _agent = build_agent()
    return _agent


def check_key(x_api_key: str = Header(default="")) -> None:
    """Enforce the optional X-API-Key header when SERVICE_API_KEY is set."""
    if settings.service_api_key and x_api_key != settings.service_api_key:
        raise HTTPException(401, "invalid API key")


@app.get("/health")
def health() -> dict:
    """Liveness probe."""
    return {"status": "ok", "model": settings.model}


@app.post("/scrape", response_model=ScrapeResponse, dependencies=[Depends(check_key)])
async def scrape(req: ScrapeRequest, agent=Depends(get_agent)) -> dict:
    """Run the agent on ``req.prompt`` and return its answer."""
    try:
        return await run_agent(agent, req.prompt)
    except Exception as exc:
        raise HTTPException(500, f"agent error: {exc}") from exc
