
# 1. Import required libraries
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


# 2. Add the existing Task 1 retrieval folder to Python's path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RETRIEVAL_PATH = PROJECT_ROOT / "retrieval"

sys.path.insert(0, str(RETRIEVAL_PATH))

# Import the existing retrieval function from Task 1
from answer import get_top_chunks


# 3. Create the FastAPI application
app = FastAPI(
    title="Knowledge Brain API",
    description="Search the Brilliant Directories Knowledge Brain",
    version="1.0.0"
)


# 4. Define the search request format
class SearchRequest(BaseModel):
    query: str


# 5. Create the POST /search endpoint
@app.post("/search")
def search_knowledge(request: SearchRequest):

    # Check that the query is not empty
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty"
        )

    try:
        # Call the existing Task 1 retrieval function
        chunks = get_top_chunks(request.query)

        results = []

        # Convert retrieved chunks into API response format
        for chunk in chunks:

            results.append({
                "content": chunk["text"],
                "title": chunk["article_title"],
                "source": chunk["url"]
            })

        return {
            "results": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Knowledge search failed: {str(error)}"
        )
