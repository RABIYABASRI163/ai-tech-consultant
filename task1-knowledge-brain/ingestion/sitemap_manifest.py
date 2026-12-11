import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
ROOT = Path(__file__).resolve().parents[2]          # the ai-tech-consultant folder
SITEMAP = ROOT / "sitemap.xml"
MANIFEST = ROOT / "task1-knowledge-brain" / "ingestion" / "manifest.json"
ARTICLE_MARKER = "/support/solutions/articles/"


def read_article_urls(path):
    """Return {url: lastmod} for help-article pages, with duplicates removed."""
    root = ET.parse(path).getroot()
    pages = {}
    for node in root.findall("s:url", NS):
        loc = (node.findtext("s:loc", default="", namespaces=NS) or "").strip()
        lastmod = (node.findtext("s:lastmod", default="", namespaces=NS) or "").strip()
        if ARTICLE_MARKER in loc and loc not in pages:
            pages[loc] = lastmod
    return pages


def load_manifest():
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"pages": {}}


def main():
    if not SITEMAP.exists():
        print(f"Sitemap not found at {SITEMAP}. Save it there first.")
        return

    current = read_article_urls(SITEMAP)
    previous = load_manifest()["pages"]

    added = [u for u in current if u not in previous]
    removed = [u for u in previous if u not in current]
    changed = [u for u in current if u in previous and previous[u]["lastmod"] != current[u]]
    unchanged = len(current) - len(added) - len(changed)

    pages = {}
    for url, lastmod in current.items():
        old = previous.get(url, {})
        status = "pending" if url in added or url in changed else old.get("status", "done")
        pages[url] = {"lastmod": lastmod, "status": status}
    for url in removed:
        pages_entry = previous[url]
        pages_entry["status"] = "removed"
        pages[url] = pages_entry

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(
        json.dumps({"checked_at": datetime.now(timezone.utc).isoformat(), "pages": pages}, indent=2),
        encoding="utf-8",
    )

    print(f"Article URLs in sitemap: {len(current)}")
    print(f"New: {len(added)}")
    print(f"Changed: {len(changed)}")
    print(f"Removed: {len(removed)}")
    print(f"Unchanged: {unchanged}")
    print(f"Manifest saved to: {MANIFEST}")


if __name__ == "__main__":
    main()