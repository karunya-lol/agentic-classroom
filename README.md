# Agentic Classroom

A true **multi-agent AI classroom** (Planner, Teacher, Classmate, Examiner, Mentor) that teaches a single student directly from their own PDF notes. Agents talk to each other in a bounded shared room, and the **Teacher teaches on a live handwritten whiteboard with voice**.

## Planned Stack (100% Free & Lightweight for 8 GB MacBook Neo)
- Python (3.11+ recommended; uses built-in `tomllib` for config)
- LangGraph (shared classroom state & bounded agent-to-agent loops), FastAPI, Chroma (local file mode), SQLite
- **LLMs**: Google Gemini API free tier by default, with optional **per-agent provider/model/key overrides** in `config.toml` (e.g. split agents across Gemini, Groq free tier, or local Ollama)
- **Embeddings**: Local ONNX `all-MiniLM-L6-v2` via Chroma (~90 MB model, no PyTorch needed)
- **Whiteboard & Voice**: Lightweight HTML/JS smartboard served by FastAPI — free handwritten fonts (`Kalam`), moving pen-tip reveal, Mermaid `handDrawn` / `Rough.js` sketches, and browser Web Speech API (zero paid image/voice APIs)

## Project Structure
```text
agentic-classroom/
├── config.toml          # Single config for LLM defaults, per-agent overrides, limits & whiteboard
├── .env.example         # Template for API keys (never commit .env)
├── .gitignore           # Excludes secrets, caches, venv, and local data
├── PROJECT_BRIEF.md     # Redesigned multi-agent architecture, 22-step plan, and rules
├── PROGRESS.md          # Daily progress log
├── requirements.txt     # Python dependencies
├── data/
│   ├── notes/           # Uploaded PDFs
│   ├── processed/       # Saved chunks, lesson plans, and question banks
│   └── db/              # Chroma vector store, SQLite DB, token logs
├── src/
│   ├── config.py        # Loads config.toml, merges per-agent LLM settings, resolves paths
│   ├── agents/          # Planner, Teacher, Classmate, Examiner, Mentor
│   ├── ingestion/       # PDF loading, chunking, embeddings
│   ├── llm/             # Per-agent LLM router and token/cost logging
│   ├── storage/         # Chroma and SQLite helpers
│   ├── graph/           # Shared ClassroomState message bus & LangGraph flow
│   └── api/             # FastAPI backend
├── ui/                  # Dark/orange HTML/JS group chat & handwritten whiteboard UI
└── tests/               # Unit tests
```

## Quick Start
Install dependencies in a virtual environment:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

**Step 1** — Verify that the config (and per-agent LLM lookup) loads correctly:
```bash
.venv/bin/python -m src.config
```

**Step 2** — Load a PDF and split it into overlapping chunks (add `--save` to write JSON to `data/processed/`):
```bash
.venv/bin/python -m src.ingestion.pdf_loader path/to/your_notes.pdf
.venv/bin/python -m unittest discover -s tests -v
```

## Roadmap
See [PROJECT_BRIEF.md](PROJECT_BRIEF.md) for the redesigned multi-agent architecture & 22-step plan, and [PROGRESS.md](PROGRESS.md) for daily updates.

## Security Note
Keep API keys in a local `.env` file (copied from `.env.example`). Never commit `.env` or real keys.
