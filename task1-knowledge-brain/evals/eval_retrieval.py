import json
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
chunks = {c["chunk_id"]: c for c in json.loads(Path("task1-knowledge-brain/retrieval/chunks.json").read_text(encoding="utf-8"))}
rows = [json.loads(l) for l in Path("task1-knowledge-brain/retrieval/embeddings_local.jsonl").read_text(encoding="utf-8").splitlines()]
ids = [r["chunk_id"] for r in rows]
matrix = np.array([r["values"] for r in rows])

cases = json.loads(Path("task1-knowledge-brain/evals/retrieval_cases.json").read_text(encoding="utf-8"))
hit1 = hit5 = 0
for case in cases:
    q = model.encode([case["question"]], normalize_embeddings=True)[0]
    top = [chunks[ids[i]]["article_title"] for i in np.argsort(-(matrix @ q))[:5]]
    expected = case["expected_title"].lower()
    ok1 = expected in top[0].lower()
    ok5 = any(expected in t.lower() for t in top)
    hit1 += ok1
    hit5 += ok5
    print("PASS" if ok5 else "FAIL", "| top1" if ok1 else "|", case["question"], "| top1 was:", top[0])

print(f"\nhit@1: {hit1}/{len(cases)}   hit@5: {hit5}/{len(cases)}")