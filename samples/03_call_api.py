"""Sample 3: call the running FastAPI service (start it first with `python main.py`)."""
import sys

import httpx


def main(prompt: str) -> None:
    """POST ``prompt`` to /scrape and print the JSON response."""
    r = httpx.post("http://127.0.0.1:8000/scrape", json={"prompt": prompt}, timeout=600)
    print(r.status_code, r.json())


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Open Hacker News and list the top 5 story titles")
