"""Deep agent construction and execution (LangChain ``deepagents``)."""
from __future__ import annotations

import uuid
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain.chat_models import init_chat_model

from app import browser
from app.config import AGENT_HOME, settings
from app.tools import ALL_TOOLS, current_session

SYSTEM_PROMPT = """You are a web-automation agent. The user gives real website names and a goal.
Be token-efficient: short thoughts, small outputs, never dump full pages.

Workflow:
1. Skills in /skills/ describe how to automate. Read the relevant SKILL.md files once.
2. For each site: call find_site_url, then explore with browser_cmd ('open <url>', 'snapshot -i').
3. Write a complete Python script and run it with run_python (pass site=<name> to log in;
   credentials arrive as env vars SITE_USER / SITE_PASS - never ask the user for them, never print them).
   Call list_credential_sites to see which sites have credentials.
4. If a run fails, re-snapshot once, fix, retry (max 3 attempts). On captcha/2FA stop and report.
5. Final answer: concise result (JSON-like), the URL used, and whether login succeeded."""


def build_agent(model: Any | None = None):
    """Create the compiled deep-agent graph. ``model`` may be a chat model or None (use MODEL env)."""
    return create_deep_agent(
        model=model or init_chat_model(settings.model),
        tools=ALL_TOOLS,
        system_prompt=SYSTEM_PROMPT,
        skills=["/skills/"],
        backend=FilesystemBackend(root_dir=AGENT_HOME, virtual_mode=True),
    )


async def run_agent(agent, prompt: str) -> dict[str, Any]:
    """Run ``prompt`` through ``agent``; return answer, tools used and the request/session id."""
    rid = uuid.uuid4().hex[:10]
    token = current_session.set(f"req-{rid}")
    try:
        result = await agent.ainvoke({"messages": [("user", prompt)]},
                                     config={"recursion_limit": settings.recursion_limit})
    finally:
        browser.close(f"req-{rid}")
        current_session.reset(token)
    msgs = result["messages"]
    tools = [tc["name"] for m in msgs for tc in (getattr(m, "tool_calls", None) or [])]
    answer = msgs[-1].content
    if isinstance(answer, list):  # content blocks -> plain text
        answer = "".join(b.get("text", "") for b in answer if isinstance(b, dict))
    return {"request_id": rid, "answer": answer, "tool_calls": tools}
