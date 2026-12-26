"""Wait until http://127.0.0.1:8000/api/health responds 200 OK, then open the browser."""

from __future__ import annotations

import time
import urllib.request
import webbrowser

URL = "http://localhost:8000"
HEALTH = "http://127.0.0.1:8000/api/health"


def main() -> int:
    for _ in range(90):
        try:
            with urllib.request.urlopen(HEALTH, timeout=2) as resp:
                if resp.status == 200:
                    webbrowser.open(URL)
                    return 0
        except Exception:
            time.sleep(1)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
