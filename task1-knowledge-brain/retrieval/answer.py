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
    question_embedding = model.encode(
        [question],
        normalize_embeddings=True
    )[0]

    scores = matrix @ question_embedding
    ranked_indices = np.argsort(-scores)

    results = []
    seen_articles = set()

    for index in ranked_indices:
        chunk = chunks[ids[index]]

        title = chunk["article_title"]
        url = chunk.get("url", "")
        content = chunk["text"].strip()

        # Skip empty or link-only chunks
        if not content or content.startswith("Link:"):
            continue

        # Avoid returning multiple chunks from the same article
        article_key = url or title

        if article_key in seen_articles:
            continue

        seen_articles.add(article_key)

        results.append({
            "text": content,
            "article_title": title,
            "url": url,
            "section": chunk.get("section", ""),
            "score": float(scores[index])
        })

        if len(results) == 5:
            break

    return results