import json, time, urllib.request, urllib.error
from pathlib import Path

MODEL = "gemini-embedding-2"
env_path = next(p for p in [Path(__file__).resolve().parents[i] / ".env" for i in range(5)] if p.exists())
env = env_path.read_text(encoding="utf-8")
key = next(l.split("=", 1)[1].strip() for l in env.splitlines() if l.startswith("GEMINI_API_KEY="))

chunks = json.loads(Path("task1-knowledge-brain/retrieval/chunks.json").read_text(encoding="utf-8"))

def embed(text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:embedContent?key={key}"
    body = json.dumps({"content": {"parts": [{"text": text}]}}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())["embedding"]["values"]

for c in chunks[:10]:
    start = time.time()
    try:
        vec = embed(c["text"])
        print(f"OK  dims={len(vec)}  {time.time()-start:.2f}s  {c['chunk_id'][:50]}")
    except urllib.error.HTTPError as e:
        print(f"ERR {e.code}: {e.read().decode('utf-8')[:300]}")
        break