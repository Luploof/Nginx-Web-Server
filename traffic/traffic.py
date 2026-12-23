import os
import random
import time
import urllib.request
import urllib.error

BASE = os.getenv("TARGET_BASE", "http://nginx").rstrip("/")
INTERVAL = float(os.getenv("INTERVAL_SECONDS", "2"))

ENDPOINTS = [
    ("/", 35),
    ("/health", 15),
    ("/api/items", 25),
    ("/api/flaky", 20),
    ("/not-found-page", 5),
]

POOL = [path for path, weight in ENDPOINTS for _ in range(weight)]


def hit(path: str) -> None:
    url = f"{BASE}{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "monitoring-lab-traffic/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            resp.read(256)
            print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} OK {resp.status} {path}", flush=True)
    except urllib.error.HTTPError as e:
        try:
            e.read(256)
        except Exception:
            pass
        print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} ERR {e.code} {path}", flush=True)
    except Exception as e:
        print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} FAIL {path} {e}", flush=True)


def main() -> None:
    print(f"Traffic generator started. target={BASE} interval={INTERVAL}s", flush=True)
    for path in ["/", "/health", "/api/items"]:
        hit(path)
        time.sleep(0.5)
    while True:
        hit(random.choice(POOL))
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
