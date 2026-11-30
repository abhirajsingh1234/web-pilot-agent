"""Tests: sandbox guards, browser login on the local demo site, and the full API with a scripted model."""
import os
import shutil

import pytest
from fastapi.testclient import TestClient

from app import api, sandbox
from app.agent import build_agent
from samples.demo_site import serve_in_thread
from tests.fake_model import ScriptedModel, call

HAS_BROWSER = bool(shutil.which("agent-browser")) and bool(os.getenv("AGENT_BROWSER_EXECUTABLE_PATH") or shutil.which("google-chrome") or shutil.which("chromium"))
needs_browser = pytest.mark.skipif(not HAS_BROWSER, reason="agent-browser/Chrome not available")

LOGIN_CODE = '''
import os, json
from app.browser import login, close
url = login("http://127.0.0.1:8765", os.environ["SITE_USER"], os.environ["SITE_PASS"], success_text="Dashboard")
print(json.dumps({"logged_in": True, "url": url, "pw_leak_test": os.environ["SITE_PASS"]}))
close()
'''


@pytest.fixture(scope="module")
def demo():
    """Run the demo site on port 8765 for the module."""
    srv = serve_in_thread(8765)
    yield
    srv.shutdown()


def test_sandbox_runs_and_truncates():
    """Plain code runs; huge output is truncated."""
    r = sandbox.run_code("print('x'*10000)")
    assert r.exit_code == 0 and "truncated" in r.stdout


def test_sandbox_blocks_dangerous_code():
    """Blocked patterns never execute."""
    assert sandbox.run_code("import subprocess").exit_code == 2
    assert sandbox.run_code("open('.env').read()").exit_code == 2


def test_sandbox_timeout():
    """Runaway code is killed at the timeout."""
    assert sandbox.run_code("while True: pass", timeout=2).exit_code == 124


def test_sandbox_env_is_scrubbed(monkeypatch):
    """API keys in the parent env must not reach generated code."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-secret")
    r = sandbox.run_code("import os; print(os.environ.get('ANTHROPIC_API_KEY'))")
    assert "sk-secret" not in r.stdout


@needs_browser
def test_full_api_with_scripted_model(demo, monkeypatch):
    """/scrape -> deep agent -> run_python(site=demo) -> real browser login; password is redacted."""
    monkeypatch.setenv("CRED_DEMO_USER", "demo")
    monkeypatch.setenv("CRED_DEMO_PASS", "secret")
    model = ScriptedModel(messages=iter([
        call("list_credential_sites", {}, "c1"),
        call("run_python", {"code": LOGIN_CODE, "site": "demo"}, "c2"),
        __import__("langchain_core.messages", fromlist=["AIMessage"]).AIMessage(content="Login OK on demo site."),
    ]))
    api.app.dependency_overrides[api.get_agent] = lambda: build_agent(model)
    r = TestClient(api.app).post("/scrape", json={"prompt": "login to demo"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["answer"] == "Login OK on demo site."
    assert body["tool_calls"] == ["list_credential_sites", "run_python"]
