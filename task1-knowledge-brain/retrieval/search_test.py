import json, sys
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
chunks = {c["chunk_id"]: c for c in json.loads(Path("task1-knowledge-brain/retrieval/chunks.json").read_text(encoding="utf-8"))}
rows = [json.loads(l) for l in Path("task1-knowledge-brain/retrieval/embeddings_local.jsonl").read_text(encoding="utf-8").splitlines()]
ids = [r["chunk_id"] for r in rows]
matrix = np.array([r["values"] for r in rows])

question = " ".join(sys.argv[1:]) or "How do I add a custom domain?"
q = model.encode([question], normalize_embeddings=True)[0]
scores = matrix @ q
for i in np.argsort(-scores)[:5]:
    c = chunks[ids[i]]
    print(f"\n{scores[i]:.3f}  {c['article_title']}  [{c['section']}]")
    print(c["text"][:200])