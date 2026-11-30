"""Sample 1: log in to the local demo site with app.browser.login (no LLM needed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.browser import ab, close, login  # noqa: E402
from samples.demo_site import serve_in_thread  # noqa: E402


def main() -> None:
    """Start demo site, log in, print landing URL and page text."""
    srv = serve_in_thread(8000)
    try:
        print("landed on:", login("http://127.0.0.1:8000", "demo", "secret", success_text="Dashboard"))
        print(ab("snapshot", "-i", "-c")[:300])
    finally:
        close()
        srv.shutdown()


if __name__ == "__main__":
    main()
