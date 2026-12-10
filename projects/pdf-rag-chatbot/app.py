import os
from dataclasses import dataclass

import faiss
import numpy as np
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

load_dotenv()
st.set_page_config(page_title="PDF RAG Chatbot", page_icon="📚", layout="wide")
st.title("📚 Chat with your PDFs")
st.caption("Retrieval-Augmented Generation: answers are grounded in passages retrieved from your documents.")

@dataclass
class Passage:
    text: str
    source: str
    page: int

@st.cache_resource
def load_embedder():
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def extract_passages(uploaded_files, chunk_size=900, overlap=150):
    passages = []
    for file in uploaded_files:
        reader = PdfReader(file)
        for page_number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if not text:
                continue
            start = 0
            while start < len(text):
                end = min(start + chunk_size, len(text))
                chunk = text[start:end].strip()
                if chunk:
                    passages.append(Passage(chunk, file.name, page_number))
                if end == len(text):
                    break
                start = end - overlap
    return passages

def build_index(passages, embedder):
    vectors = embedder.encode(
        [p.text for p in passages],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    ).astype("float32")
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return index

def retrieve(question, passages, embedder, index, top_k):
    query_vector = embedder.encode(
        [question], convert_to_numpy=True, normalize_embeddings=True
    ).astype("float32")
    scores, ids = index.search(query_vector, min(top_k, len(passages)))
    return [(passages[int(i)], float(score)) for i, score in zip(ids[0], scores[0]) if i >= 0]

def answer_with_gemini(question, matches, api_key, model_name):
    client = genai.Client(api_key=api_key)
    context = "\n\n".join(
        f"[Source: {p.source}, page {p.page}]\n{p.text}" for p, _ in matches
    )
    prompt = f"""You are a careful document question-answering assistant.
Answer the user's question using ONLY the context below.
If the context does not contain the answer, say: "I could not find enough information in the uploaded PDFs."
Do not invent facts. Include source file names and page numbers in your answer.

CONTEXT:
{context}

QUESTION:
{question}
"""
    response = client.models.generate_content(model=model_name, contents=prompt)
    return response.text or "The model returned an empty response."

api_key = os.getenv("GEMINI_API_KEY", "")
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Gemini API key", value=api_key, type="password")
    model_name = st.text_input("Gemini model", value="gemini-2.5-flash")
    top_k = st.slider("Retrieved passages", min_value=1, max_value=8, value=4)
    st.caption("Your API key is used only for this session.")

uploads = st.file_uploader("Upload PDF documents", type=["pdf"], accept_multiple_files=True)
if uploads:
    with st.spinner("Extracting text and building the search index..."):
        try:
            passages = extract_passages(uploads)
            if not passages:
                st.error("No selectable text found. Scanned PDFs require OCR, which this demo does not include.")
                st.stop()
            embedder = load_embedder()
            index = build_index(passages, embedder)
            st.session_state["rag_data"] = {
                "passages": passages, "index": index, "files": [f.name for f in uploads]
            }
        except Exception as exc:
            st.error(f"Could not process the PDFs: {exc}")
            st.stop()

data = st.session_state.get("rag_data")
if data:
    st.success(f"Indexed {len(data['passages'])} text chunks from: {', '.join(data['files'])}")
    question = st.text_input("Ask a question about your documents")
    if st.button("Get answer", type="primary", disabled=not question.strip()):
        if not api_key:
            st.warning("Add your Gemini API key in the sidebar first.")
        else:
            with st.spinner("Retrieving relevant passages and generating an answer..."):
                try:
                    matches = retrieve(question, data["passages"], load_embedder(), data["index"], top_k)
                    st.subheader("Answer")
                    st.write(answer_with_gemini(question, matches, api_key, model_name))
                    with st.expander("Retrieved source passages"):
                        for passage, score in matches:
                            st.markdown(f"**{passage.source} — page {passage.page}** · similarity {score:.3f}")
                            st.write(passage.text)
                except Exception as exc:
                    st.error(f"Request failed: {exc}")
else:
    st.info("Upload at least one text-based PDF to begin.")
