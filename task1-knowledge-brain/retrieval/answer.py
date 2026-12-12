
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


# 1. Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# 2. Find the retrieval data files
RETRIEVAL_DIR = Path(__file__).resolve().parent

chunks = {
    c["chunk_id"]: c
    for c in json.loads(
        (RETRIEVAL_DIR / "chunks.json").read_text(encoding="utf-8")
    )
}


# 3. Load saved embeddings
rows = [
    json.loads(line)
    for line in (
        RETRIEVAL_DIR / "embeddings_local.jsonl"
    ).read_text(encoding="utf-8").splitlines()
    if line.strip()
]

ids = [row["chunk_id"] for row in rows]

matrix = np.array(
    [row["values"] for row in rows],
    dtype=np.float32
)


# 4. Retrieve the five most relevant chunks
def get_top_chunks(question):

    # Convert the question into an embedding
    question_embedding = model.encode(
        [question],
        normalize_embeddings=True
    )[0]

    # Calculate similarity scores
    scores = matrix @ question_embedding

    # Find the five highest-scoring chunks
    top_indices = np.argsort(-scores)[:5]

    results = []

    for index in top_indices:
        chunk = chunks[ids[index]]

        results.append({
            "text": chunk["text"],
            "article_title": chunk["article_title"],
            "url": chunk.get("url", ""),
            "section": chunk.get("section", ""),
            "score": float(scores[index])
        })

    return results
