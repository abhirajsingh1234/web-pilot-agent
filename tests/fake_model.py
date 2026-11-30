"""Scripted chat model so the whole agent/API pipeline can be tested without an LLM API key."""
from __future__ import annotations

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage


class ScriptedModel(GenericFakeChatModel):
    """Replays a fixed list of AIMessages (tool calls first, final answer last)."""

    def bind_tools(self, tools, **kwargs):
        """Tool binding is a no-op: the script already contains the tool calls."""
        return self


def call(name: str, args: dict, id_: str) -> AIMessage:
    """Build an AIMessage that requests one tool call."""
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": id_}])
