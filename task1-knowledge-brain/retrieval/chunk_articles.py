import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLE_DIR = ROOT / "task1-knowledge-brain" / "ingestion" / "articles"
OUT = ROOT / "task1-knowledge-brain" / "retrieval" / "chunks.json"
MAX_CHARS = 1000


def split_text(text):
    if len(text) <= MAX_CHARS:
        return [text]
    pieces, current = [], ""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if current and len(current) + len(sentence) > MAX_CHARS:
            pieces.append(current.strip())
            current = ""
        current += sentence + " "
    if current.strip():
        pieces.append(current.strip())
    return pieces


def main():
    chunks = []
    for path in sorted(ARTICLE_DIR.glob("*.json")):
        article = json.loads(path.read_text(encoding="utf-8"))
        for s_index, section in enumerate(article["sections"]):
            text = " ".join(section["text"]).strip()
            if not text:
                continue
            images = [img for img in article["images"] if img["section"] == section["heading"]]
            for p_index, piece in enumerate(split_text(text)):
                chunks.append({
                    "chunk_id": f"{path.stem}-{s_index}-{p_index}",
                    "article_title": article["title"],
                    "url": article["url"],
                    "section": section["heading"],
                    "text": piece,
                    "images": [{"src": i["src"], "alt": i["alt"]} for i in images] if p_index == 0 else [],
                })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(chunks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Articles read: {len(list(ARTICLE_DIR.glob('*.json')))}")
    print(f"Chunks created: {len(chunks)}")
    print(f"Saved to: {OUT}")


if __name__ == "__main__":
    main()