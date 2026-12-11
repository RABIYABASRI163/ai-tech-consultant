import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "task1-knowledge-brain" / "ingestion" / "manifest.json"
OUT_DIR = ROOT / "task1-knowledge-brain" / "ingestion" / "articles"


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def parse_article(html, url):
    soup = BeautifulSoup(html, "html.parser")
    body = soup.find(class_="article-body")
    if body is None:
        return None

    h1 = soup.find("h1")
    title = clean(h1.get_text(" ")) if h1 else ""

    sections = []
    images = []
    current = {"heading": title, "text": []}

    for el in body.find_all(["h2", "h3", "h4", "p", "li", "table", "img"]):
        if el.name in ("h2", "h3", "h4"):
            if current["text"]:
                sections.append(current)
            current = {"heading": clean(el.get_text(" ")), "text": []}
        elif el.name == "img":
            src = el.get("src", "")
            if src:
                images.append({
                    "src": src,
                    "alt": clean(el.get("alt", "")),
                    "section": current["heading"],
                })
        else:
            text = clean(el.get_text(" "))
            if text:
                current["text"].append(text)

    if current["text"]:
        sections.append(current)

    body_text = " ".join(s["heading"] + " " + " ".join(s["text"]) for s in sections)
    return {
        "url": url,
        "title": title,
        "sections": sections,
        "images": images,
        "content_hash": hashlib.sha256(body_text.encode("utf-8")).hexdigest(),
        "parsed_at": datetime.now(timezone.utc).isoformat(),
    }


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parsed = 0
    for url, entry in manifest["pages"].items():
        if entry.get("status") != "done" or "saved_to" not in entry:
            continue
        html = (ROOT / entry["saved_to"]).read_text(encoding="utf-8")
        article = parse_article(html, url)
        if article is None:
            print(f"NO ARTICLE BODY FOUND: {url}")
            continue
        out = OUT_DIR / (Path(entry["saved_to"]).stem + ".json")
        out.write_text(json.dumps(article, indent=2, ensure_ascii=False), encoding="utf-8")
        parsed += 1
        print(f"{article['title'][:60]} | sections: {len(article['sections'])} | images: {len(article['images'])}")
    print(f"Parsed {parsed} articles into {OUT_DIR}")


if __name__ == "__main__":
    main()