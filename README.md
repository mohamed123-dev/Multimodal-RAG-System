# Multimodal RAG System

A production-ready **Multimodal Retrieval-Augmented Generation (RAG)** system that ingests PDFs and images, stores them in a vector database, and answers questions with grounded citations using Groq LLM.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Next.js)                       │
│   Chat UI · Upload Panel · Source Citations · Live Metrics      │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP / REST
┌────────────────────────────▼────────────────────────────────────┐
│                       BACKEND (FastAPI)                         │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────────┐ │
│  │  /documents  │  │   /images    │  │       /rag            │ │
│  │   upload     │  │   upload     │  │  query · retrieve     │ │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬────────────┘ │
│         │                 │                      │              │
│  ┌──────▼─────────────────▼──────────────────────▼──────────┐  │
│  │                    RAG PIPELINE                           │  │
│  │  TextEmbedder  →  ChromaDB   ←  CLIPEmbedder             │  │
│  │  (SentTrans.)     (Vector DB)   (image/text CLIP)        │  │
│  │                     │                                     │  │
│  │              RetrievalEngine                              │  │
│  │                     │                                     │  │
│  │              PromptBuilder                                │  │
│  │                     │                                     │  │
│  │              Groq LLM (llama3-70b)                        │  │
│  │                     │                                     │  │
│  │              EvaluationLogger                             │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, FastAPI, Uvicorn |
| Text Embeddings | SentenceTransformers (`all-MiniLM-L6-v2`) |
| Image Embeddings | OpenAI CLIP (`clip-vit-base-patch32`) |
| Vector DB | ChromaDB (persistent, cosine similarity) |
| LLM | Groq API (`llama3-70b-8192`) |
| Frontend | Next.js 14, React 18, Tailwind CSS |
| Containerisation | Docker, Docker Compose |

---

## Project Structure

```
tekup-project/
├── backend/
│   ├── app/
│   │   ├── api/routes/          # FastAPI route handlers
│   │   │   ├── documents.py     # PDF upload & ingestion
│   │   │   ├── images.py        # Image upload & ingestion
│   │   │   ├── query.py         # RAG query endpoints
│   │   │   └── health.py        # Health check & stats
│   │   ├── core/                # Config, logging, exceptions
│   │   ├── models/              # Pydantic schemas
│   │   ├── services/            # Embedding & vector store services
│   │   │   ├── text_embedder.py
│   │   │   ├── image_embedder.py
│   │   │   ├── vector_store.py
│   │   │   ├── document_ingestion.py
│   │   │   └── image_ingestion.py
│   │   ├── rag/                 # RAG pipeline components
│   │   │   ├── retrieval.py
│   │   │   ├── prompt_builder.py
│   │   │   ├── llm_service.py
│   │   │   ├── evaluation.py
│   │   │   └── pipeline.py
│   │   └── utils/               # Chunker, file validation
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js App Router
│   │   ├── components/          # React UI components
│   │   ├── hooks/               # useChat, useFileUpload
│   │   ├── lib/                 # API client, utils
│   │   └── types/               # TypeScript interfaces
│   ├── Dockerfile
│   └── package.json
│
├── docker-compose.yml
└── .env.example
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- [Groq API key](https://console.groq.com/keys)

### 1 — Backend

```bash
cd backend

# Create and activate virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env and set GROQ_API_KEY=gsk_...

# Start the server
uvicorn app.main:app --reload --port 8000
```

### 2 — Frontend

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
# Edit .env.local — set NEXT_PUBLIC_API_URL=http://localhost:8000

# Start dev server
npm run dev
```

Open **http://localhost:3000**

### 3 — Docker (full stack)

```bash
# Copy and configure environment
cp .env.example backend/.env
# Edit backend/.env — set GROQ_API_KEY

# Build and start all services
docker compose up --build

# Backend:  http://localhost:8000
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

---

## API Reference

Interactive docs available at **http://localhost:8000/docs** (Swagger UI) and **http://localhost:8000/redoc** (ReDoc).

### Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/v1/health` | System health check |
| `GET` | `/api/v1/stats` | Vector store statistics |
| `POST` | `/api/v1/documents/upload` | Ingest a PDF document |
| `POST` | `/api/v1/images/upload` | Ingest an image |
| `POST` | `/api/v1/rag/query` | Text-based RAG query |
| `POST` | `/api/v1/rag/query-with-image` | Multimodal RAG query |
| `POST` | `/api/v1/rag/retrieve` | Raw retrieval (no LLM) |

### Example: Ingest PDF

```bash
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -F "file=@/path/to/document.pdf"
```

```json
{
  "document_id": "a3f1b2c4d5e6f7a8",
  "filename": "document.pdf",
  "total_pages": 12,
  "total_chunks": 47,
  "message": "Successfully ingested 47 chunks from 12 pages."
}
```

### Example: RAG Query

```bash
curl -X POST http://localhost:8000/api/v1/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the main findings?", "query_type": "text", "top_k": 5}'
```

```json
{
  "query": "What are the main findings?",
  "answer": "Based on the documents, the main findings are...",
  "sources": [
    {
      "source": "document.pdf",
      "modality": "text",
      "page_number": 3,
      "score": 0.923,
      "chunk_id": "a3f1b2c4_p3_c0"
    }
  ],
  "confidence_score": 0.847,
  "retrieval_time_ms": 42.1,
  "llm_time_ms": 1203.5,
  "total_time_ms": 1251.8,
  "model_used": "llama3-70b-8192"
}
```

---

## Configuration Reference

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | *(required)* | Groq API key |
| `GROQ_MODEL` | `llama3-70b-8192` | LLM model name |
| `LLM_TEMPERATURE` | `0.2` | Generation temperature |
| `LLM_MAX_TOKENS` | `1024` | Max output tokens |
| `TEXT_EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | SentenceTransformer model |
| `CLIP_MODEL_NAME` | `openai/clip-vit-base-patch32` | CLIP model |
| `CHROMA_PERSIST_DIR` | `./chroma_db` | Vector DB storage path |
| `CHUNK_SIZE` | `500` | Tokens per text chunk |
| `CHUNK_OVERLAP` | `50` | Overlap tokens between chunks |
| `TOP_K_RESULTS` | `5` | Number of retrieved chunks |
| `MAX_UPLOAD_SIZE_MB` | `50` | Maximum upload file size |

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## Evaluation & Logging

Every query is logged to `backend/logs/evaluation.jsonl` with:

- Query ID, text, and type
- Number of retrieved chunks
- Average retrieval score
- Confidence score (heuristic)
- Retrieval latency (ms)
- LLM latency (ms)
- Total pipeline latency (ms)
- Model used

```bash
# Stream live evaluation logs
tail -f backend/logs/evaluation.jsonl | python -m json.tool
```

---

## License

MIT
