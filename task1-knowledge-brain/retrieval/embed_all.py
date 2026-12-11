import json, time, urllib.request, urllib.error
from pathlib import Path

MODEL = "gemini-embedding-2"
BATCH = 50
SLEEP = 2.0  # seconds between batches, to stay under free-tier limits

def load_key():
    for i in range(5):
        p = Path(__file__).resolve().parents[i] / ".env"
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.startswith("GEMINI_API_KEY="):
                    return line.split("=", 1)[1].strip()
    raise SystemExit("GEMINI_API_KEY not found in .env")

KEY = load_key()
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:batchEmbedContents?key={KEY}"
CHUNKS = Path("task1-knowledge-brain/retrieval/chunks.json")
OUT = Path("task1-knowledge-brain/retrieval/embeddings.jsonl")

chunks = json.loads(CHUNKS.read_text(encoding="utf-8"))
done = set()
if OUT.exists():
    for line in OUT.read_text(encoding="utf-8").splitlines():
        done.add(json.loads(line)["chunk_id"])
todo = [c for c in chunks if c["chunk_id"] not in done]
print("total:", len(chunks), "already done:", len(done), "to do:", len(todo))

def call(texts):
    body = json.dumps({"requests": [
        {"model": f"models/{MODEL}", "content": {"parts": [{"text": t}]}} for t in texts
    ]}).encode("utf-8")
    for attempt in range(6):
        req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return [e["values"] for e in json.loads(r.read())["embeddings"]]
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 5:
                wait = 30 * (attempt + 1)
                print(f"HTTP {e.code}, waiting {wait}s")
                time.sleep(wait)
                continue
            raise

with OUT.open("a", encoding="utf-8") as f:
    for i in range(0, len(todo), BATCH):
        batch = todo[i:i + BATCH]
        vectors = call([c["text"] for c in batch])
        for c, v in zip(batch, vectors):
            f.write(json.dumps({"chunk_id": c["chunk_id"], "values": v}) + "\n")
        f.flush()
        print(f"{i + len(batch)}/{len(todo)} done")
        time.sleep(SLEEP)

print("finished")