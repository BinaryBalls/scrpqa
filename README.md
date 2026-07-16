# SCRPQA — Sanskrit Compound Resolver & Philosophical QA System
**Medicaps University | B.Tech CSE Major Project | 2025–2026**

A RAG-based AI system for Sanskrit-grounded Bhagavad Gita querying, with Sanskrit NLP preprocessing (sandhi splitting + compound decomposition), dual-layer ChromaDB indexing, LaBSE embeddings, cross-encoder reranking, Groq LLaMA 3.3 70B generation, and RAGAS-based Adaptive Re-Retrieval (ARR).

---

## Project Structure

```
scrpqa/
├── data/                        # Corpus data and eval dataset
│   ├── gita_corpus.json         # Structured Gita shlokas (generated)
│   ├── dataset_75qa.json        # Evaluation Q&A dataset
│   ├── prepare_corpus.py        # Fetch + structure raw Gita data
│   └── chunk_verses.py          # Validate + chunk corpus by shloka
│
├── snp/                         # Sanskrit NLP Preprocessor
│   ├── sandhi_split.py          # Sandhi splitting via indic-nlp-library
│   └── compound_decomp.py       # Samasa decomp via Heritage Parser API
│
├── embed/                       # Embedding + Indexing
│   ├── labse_encoder.py         # LaBSE encoder wrapper
│   └── chroma_index.py          # ChromaDB dual-layer indexing
│
├── retrieval/                   # Semantic Retrieval
│   ├── biencoder.py             # Bi-encoder retrieval from ChromaDB
│   └── crossencoder.py          # Cross-encoder reranking
│
├── generation/                  # LLM Answer Generation
│   ├── llm_generator.py         # Groq API wrapper
│   └── prompt_templates.py      # System + user prompt templates
│
├── eval/                        # Evaluation + ARR
│   ├── ragas_scorer.py          # RAGAS metrics computation
│   ├── adaptive_retrieval.py    # ARR module
│   └── dataset_builder.py       # Helpers to build eval dataset
│
├── api/                         # FastAPI Backend
│   ├── main.py                  # App entry point
│   ├── models.py                # Pydantic request/response models
│   ├── database.py              # SQLite + SQLAlchemy setup
│   └── routes/
│       ├── query.py             # POST /query
│       ├── evaluate.py          # GET /evaluate
│       └── diagnostics.py       # GET /diagnostics/{query_id}
│
├── experiments/
│   └── ablation.py              # Ablation study runner
│
├── frontend/                    # React + TypeScript UI
│   └── src/
│       ├── App.tsx
│       └── components/
│           ├── QueryPanel.tsx
│           ├── VerseCard.tsx
│           ├── ConfidenceBar.tsx
│           └── DiagnosticsPanel.tsx
│
├── chroma_db/                   # ChromaDB persistence (auto-created)
├── scrpqa.db                    # SQLite query log (auto-created)
├── .env.example                 # Environment variable template
├── requirements.txt             # Python dependencies
└── README.md
```

---

## Setup

### 1. Clone & install Python deps
```bash
cd scrpqa
pip install -r requirements.txt
```

### 2. Set environment variables
```bash
cp .env.example .env
# Fill in GROQ_API_KEY in .env
```

### 3. Prepare the corpus
```bash
python data/prepare_corpus.py
python data/chunk_verses.py
```

### 4. Run Sanskrit NLP preprocessing + build index
```bash
python embed/chroma_index.py
```

### 5. Start the backend
```bash
uvicorn api.main:app --reload --port 8000
```

### 6. Start the frontend
```bash
cd frontend
npm install
npm run dev
```

---

## Pipeline Overview

```
User Query (English)
    → Sanskrit NLP Preprocessor (sandhi split + compound decomp)
    → LaBSE Embedding
    → ChromaDB Dual-Index Retrieval (Sanskrit + English collections)
    → Cross-Encoder Reranking (top-5)
    → LLaMA 3.3 70B via Groq (grounded generation)
    → RAGAS Faithfulness Scoring
    → ARR if faithfulness < 0.70 (expand to top-10, regenerate)
    → Grounded Answer + Verse Citations
```

---

## Ablation Study

Run all three configurations against the 75-query eval set:
```bash
python experiments/ablation.py
```
Outputs a JSON report comparing:
- Baseline English RAG
- + Sanskrit Preprocessing
- + ARR (Full System)
