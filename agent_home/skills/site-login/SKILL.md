---
name: site-login
description: How to log in to a website using configured credentials (SITE_USER / SITE_PASS env vars) inside run_python.
---
# Site login

1. `list_credential_sites`; if the site is missing, do a public (no-login) scrape and say so.
2. Find the login URL with `find_site_url`, verify with `browser_cmd "open <url>"` + `"snapshot -i"`.
3. Run with `run_python(code, site="<name>")`. Credentials appear only as env vars:
```python
import os, json
from app.browser import login, ab, snap, close
url = login("https://example.com/login", os.environ["SITE_USER"], os.environ["SITE_PASS"],
            success_text="Dashboard")        # text visible only after login
print(json.dumps({"logged_in": True, "url": url}))
close()
```
4. Verify success: URL changed away from /login and `success_text` appeared. Report honestly if not.
5. Multi-step forms (email first, then password): `fill` email -> `click Continue` -> `wait` -> `snapshot -i` -> fill password.
6. Captcha / 2FA / OTP: STOP and report; do not attempt to bypass.
7. Never print or return the password.
