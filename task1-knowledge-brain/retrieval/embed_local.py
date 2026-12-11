import json
from pathlib import Path
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")  # small model, downloads once (~90 MB)
chunks = json.loads(Path("task1-knowledge-brain/retrieval/chunks.json").read_text(encoding="utf-8"))
texts = [c["article_title"] + ". " + c["text"] for c in chunks]
vectors = model.encode(texts, batch_size=64, show_progress_bar=True, normalize_embeddings=True)

out = Path("task1-knowledge-brain/retrieval/embeddings_local.jsonl")
with out.open("w", encoding="utf-8") as f:
    for c, v in zip(chunks, vectors):
        f.write(json.dumps({"chunk_id": c["chunk_id"], "values": v.tolist()}) + "\n")
print("saved", len(chunks), "vectors of size", vectors.shape[1])