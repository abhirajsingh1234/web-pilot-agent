"""Tiny local website with a login form, used by samples and tests (user: demo / pass: secret)."""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

LOGIN = (b"<html><body><h1>Sign in</h1><form method=post action=/login>"
         b"<label>Username <input name=username></label><label>Password <input name=password type=password></label>"
         b"<button type=submit>Log in</button></form></body></html>")
DASH = b"<html><body><h1>Dashboard</h1><p>Welcome, demo. Balance: 1,250.00</p><a href='/'>Logout</a></body></html>"


class Handler(BaseHTTPRequestHandler):
    """Serves the login page, accepts POST /login, sets a cookie, serves /dashboard."""

    def log_message(self, *a):  # silence request logs
        """Disable default logging."""

    def do_GET(self):
        """Dashboard when cookie is set, else login page."""
        ok = "sid=ok" in (self.headers.get("Cookie") or "")
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
        self.wfile.write(DASH if ok and self.path == "/dashboard" else LOGIN)

    def do_POST(self):
        """Validate credentials and redirect."""
        body = parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
        good = body.get("username") == ["demo"] and body.get("password") == ["secret"]
        self.send_response(302); self.send_header("Location", "/dashboard" if good else "/")
        if good:
            self.send_header("Set-Cookie", "sid=ok; Path=/")
        self.end_headers()


def serve_in_thread(port: int = 8000) -> HTTPServer:
    """Start the demo site in a daemon thread and return the server (call .shutdown() to stop)."""
    srv = HTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    print("demo site on http://127.0.0.1:8000  (demo/secret)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
