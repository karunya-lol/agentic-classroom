# Agentic Classroom

A low-cost team of AI agents (Planner, Teacher, Classmate, Examiner, Mentor) that teaches a single student directly from their own notes.

## Planned Stack (100% Free & Lightweight for 8 GB MacBook Neo)
- Python (3.11+ recommended; uses built-in `tomllib` for config)
- LangGraph, FastAPI, Chroma (local file mode), SQLite, Streamlit
- **LLM**: Google Gemini API free tier by default (no credit card, zero local RAM used; Groq free tier is an easy swap in `config.toml`)
- **Embeddings**: Local ONNX `all-MiniLM-L6-v2` via Chroma (small ~90 MB model, no heavy PyTorch install)
- **Voice & Whiteboard**: Free browser Web Speech API + Mermaid diagram text

## Project Structure
```text
agentic-classroom/
├── config.toml          # Single config file for provider, model, limits, paths
├── .env.example         # Template for API keys (never commit .env)
├── .gitignore           # Excludes secrets, caches, venv, and local data
├── PROJECT_BRIEF.md     # Project goals, plan, and rules
├── PROGRESS.md          # Daily progress log
├── data/
│   ├── notes/           # Uploaded PDFs
│   ├── processed/       # Saved lesson plans and question banks
│   └── db/              # Chroma vector store, SQLite DB, token logs
├── src/
│   ├── config.py        # Loads config.toml and resolves project paths
│   ├── agents/          # Planner, Teacher, Classmate, Examiner, Mentor
│   ├── ingestion/       # PDF loading, chunking, embeddings
│   ├── llm/             # LLM wrapper and token logging
│   ├── storage/         # Chroma and SQLite helpers
│   ├── graph/           # LangGraph flow
│   └── api/             # FastAPI backend
├── ui/                  # Streamlit frontend
└── tests/               # Tests
```

## Quick Start (Step 1)
Verify that the config loads correctly (no extra packages needed yet):
```bash
python3 -m src.config
```

## Roadmap
See [PROJECT_BRIEF.md](PROJECT_BRIEF.md) for the full 22-step plan and [PROGRESS.md](PROGRESS.md) for daily updates.

## Security Note
Keep API keys in a local `.env` file (copied from `.env.example`). Never commit `.env` or real keys.
