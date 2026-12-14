import json
import re
from pathlib import Path
import streamlit as st
st.set_page_config(page_title="AI Tech Consultant", page_icon="🧠", layout="wide")
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "task1-knowledge-brain" / "retrieval" / "chunks.json"
@st.cache_data
def load_chunks():
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)
def search_knowledge(query, chunks, limit=5):
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    stop_words = {"the", "is", "a", "an", "and", "or", "to", "for", "of", "in", "on", "how", "what"}
    terms -= stop_words
    if not terms:
        return []
    results = []
    for chunk in chunks:
        title = chunk.get("article_title", "")
        text = chunk.get("text", "")
        section = chunk.get("section", "")
        searchable = f"{title} {section} {text}".lower()
        score = sum(
            len(re.findall(r"\b" + re.escape(term) + r"\b", searchable))
            for term in terms
        )
        if score > 0:
            results.append((score, chunk))
    results.sort(key=lambda item: item[0], reverse=True)
    return results[:limit]
st.title("AI Tech Consultant")
st.subheader("Knowledge Brain")
st.write("Search the Brilliant Directories technical support knowledge base.")
try:
    chunks = load_chunks()
    st.success(f"Knowledge base loaded: {len(chunks):,} chunks")
except Exception as error:
    st.error(f"Could not load knowledge base: {error}")
    st.stop()
query = st.text_input(
    "Ask a technical question",
    placeholder="How can I reset my password?"
)
if st.button("Search Knowledge Base", type="primary"):
    if not query.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Searching..."):
            results = search_knowledge(query, chunks)
        if not results:
            st.warning("No matching articles found. Try different keywords.")
        else:
            st.subheader("Search Results")
            for index, (score, item) in enumerate(results, 1):
                with st.expander(f"{index}. {item.get('article_title', 'Untitled')}"):
                    st.write(item.get("text", ""))
                    st.caption(f"Section: {item.get('section', 'N/A')}")
                    url = item.get("url", "")
                    if url:
                        st.markdown(f"[Read original support article]({url})")
