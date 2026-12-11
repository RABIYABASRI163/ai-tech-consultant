import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "task1-knowledge-brain" / "ingestion" / "manifest.json"
RAW_DIR = ROOT / "task1-knowledge-brain" / "ingestion" / "raw"
ROBOTS_URL = "https://support.brilliantdirectories.com/robots.txt"
USER_AGENT = "AI-Tech-Consultant-Capstone/1.0 (student project; contact: basrir096@gmail.com)"
DELAY_SECONDS = 2.0      # pause between pages, to be polite
MAX_ATTEMPTS = 3         # retries for temporary errors only
TIMEOUT_SECONDS = 20


def now():
    return datetime.now(timezone.utc).isoformat()


def safe_name(url):
    tail = url.split("/articles/")[-1]
    return re.sub(r"[^A-Za-z0-9_-]", "_", tail)[:120]


def save_manifest(manifest):
    manifest["checked_at"] = now()
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
        return response.read().decode("utf-8", errors="replace")


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    pages = manifest["pages"]

    robots = urllib.robotparser.RobotFileParser()
    robots.set_url(ROBOTS_URL)
    robots.read()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    todo = [url for url, entry in pages.items() if entry["status"] == "pending" or (entry["status"] == "failed" and entry.get("error") != "HTTP 404")][:limit]
    print(f"Crawling {len(todo)} pages (limit was {limit}).")

    for url in todo:
        entry = pages[url]

        if not robots.can_fetch(USER_AGENT, url):
            entry["status"] = "blocked_by_robots"
            save_manifest(manifest)
            print(f"BLOCKED by robots.txt: {url}")
            continue

        succeeded = False
        for attempt in range(1, MAX_ATTEMPTS + 1):
            entry["attempts"] = entry.get("attempts", 0) + 1
            try:
                html = fetch(url)
                path = RAW_DIR / f"{safe_name(url)}.html"
                path.write_text(html, encoding="utf-8")
                entry["status"] = "done"
                entry["saved_to"] = str(path.relative_to(ROOT))
                entry["fetched_at"] = now()
                entry.pop("error", None)
                succeeded = True
                print(f"OK ({len(html)} chars): {url}")
                break
            except urllib.error.HTTPError as error:
                entry["error"] = f"HTTP {error.code}"
                if error.code in (404, 410):      # permanent: do not retry
                    break
            except Exception as error:            # temporary: retry with backoff
                entry["error"] = str(error)
            if attempt < MAX_ATTEMPTS:
                time.sleep(2 ** attempt + random.random())

        if not succeeded and entry["status"] == "pending":
            entry["status"] = "failed"
            print(f"FAILED: {url} ({entry.get('error')})")

        save_manifest(manifest)               # checkpoint after every page
        time.sleep(DELAY_SECONDS)

    counts = {}
    for entry in pages.values():
        counts[entry["status"]] = counts.get(entry["status"], 0) + 1
    print("Status counts:", counts)


if __name__ == "__main__":
    main()