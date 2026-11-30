"""Sample 2: scrape a public page (GitHub repo) - title and first links, token-efficient."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.browser import ab, close, snap  # noqa: E402


def main(url: str = "https://github.com/vercel-labs/agent-browser") -> None:
    """Open ``url`` and print a compact JSON summary."""
    try:
        ab("open", url)
        links = [e.name for e in snap() if e.role == "link"][:8]
        print(json.dumps({"title": ab("get", "title").strip(), "links": links}, indent=1))
    finally:
        close()


if __name__ == "__main__":
    main(*sys.argv[1:2])
