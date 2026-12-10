# PDF RAG Chatbot

Ask questions about uploaded PDF documents. The app extracts text, splits it into overlapping chunks, embeds each chunk with Sentence Transformers, retrieves relevant chunks using FAISS, and asks Gemini to answer using only the retrieved context.

## Features
- Upload one or more PDF files.
- Local semantic retrieval with `all-MiniLM-L6-v2` and FAISS.
- Gemini-generated answers grounded in retrieved passages.
- Source file and page references for retrieved passages.
- Refuses to answer when the retrieved context is insufficient.

## Setup
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file based on `.env.example` and add a Gemini API key from Google AI Studio.

```bash
streamlit run app.py
```

The first run downloads the embedding model. PDF content is processed in memory and is not saved by this app.

## Architecture
PDFs → text extraction → chunking → Sentence Transformer embeddings → FAISS retrieval → Gemini answer with source context.

## Limitations
- Scanned/image-only PDFs need OCR, which is not included.
- Retrieval quality depends on document text quality and chunk settings.
- The Gemini API requires a valid API key and internet access.
- This is a learning/demo application, not a secure document-management service.
