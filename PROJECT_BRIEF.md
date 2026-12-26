# Agentic Classroom: project brief

## Goal
A true **multi-agent AI classroom** that teaches from a student's own notes — where agents actively talk to each other inside a shared room, the **Teacher teaches on a live handwritten whiteboard with voice**, and API load stays low by supporting **per-agent providers/models**. First make it work properly for ONE student.

## Architecture (Shared Multi-Agent Room)
All 5 agents sit on a shared `ClassroomState` message bus (each message records `speaker`, `to`, `content`, and `round`). A lightweight **Coordinator** in plain Python enforces hard guardrails (`max_rounds`, rolling context window, and grounding in PDF chunks) so agents collaborate purposefully without infinite loops or hallucinated agreement.

The student can watch the agents discuss live like a group chat, toggle internal review rounds on/off, and jump in by typing or mic at any time.

### Agents (separate prompts, purposeful collaboration)
| Agent | Job | Talks to |
|---|---|---|
| Planner | Turns the notes or syllabus into a lesson path & adapts pacing | Teacher, Mentor |
| Teacher | Explains one concept at a time from the notes using structured `speech` + `board_steps` + `citations` (handwritten whiteboard + voice) | Classmate, Examiner, Planner, Student |
| Classmate | Acts as a curious/skeptical peer — catches skipped steps, asks doubts, or makes a mistake for the student to correct | Teacher, Student |
| Examiner | Drafts & runs quizzes from a saved bank, checks grounding with Teacher, grades answers | Teacher, Mentor, Student |
| Mentor | Tracks weak topics, updates strategy, decides revise (re-teach differently) or move on | Examiner, Planner, Teacher, Student |

### Purposeful Agent-to-Agent Loops (capped by `max_review_rounds`)
- **Teacher ↔ Classmate** (1–2 rounds): Classmate spots missing steps or confusing wording; Teacher refines the explanation and can add a note/arrow right onto the whiteboard.
- **Examiner ↔ Teacher** (1 round): Teacher fact-checks quiz questions against retrieved PDF chunks so out-of-notes questions are rejected before reaching the student.
- **Examiner → Mentor** (1 handoff): Passes exact score and missed concepts.
- **Mentor ↔ Planner** (1 round): Adjusts the lesson path (insert visual revision vs. unlock next topic).
- Score below 60%: re-teach in a different way (new analogy + board sketch).

## Stack (100% Free & Lightweight for 8 GB MacBook Neo)
- Python (3.11+ recommended; uses built-in `tomllib` for config)
- LangGraph (shared classroom state & bounded multi-agent graph)
- FastAPI (backend + serves lightweight HTML/JS whiteboard UI)
- Chroma (local file mode) + local ONNX `all-MiniLM-L6-v2` embeddings (no PyTorch)
- SQLite (student progress, weak topics, chat history)
- **LLMs**: Free-tier cloud by default (`gemini`). `config.toml` supports **optional per-agent `provider` / `model` / `api_key_env` overrides** (e.g. split agents across Gemini + Groq free tiers, or local Ollama) to spread rate limits and match each agent's role.
- **UI**: Lightweight HTML/CSS/JS served by FastAPI for smooth 60 fps handwritten whiteboard + voice sync (simple CLI/HTML test view first in Step 8; Streamlit only if still wanted for quick admin/debug views).

## Cost, Quota & Safety Rules
- **Per-agent routing**: Default `[llm]` key works out of the box; optional `[llm.agents.<name>]` spreads load across *different providers* (avoid abusing multiple free accounts on one provider).
- **Hard loop caps**: Every agent-to-agent discussion stops after `max_review_rounds` (plain Python code, not an LLM call).
- **Grounded collaboration**: Send only 3–4 relevant PDF chunks with page numbers to prevent echo-chamber hallucinations.
- **Compact memory**: Keep the last few messages (`recent_messages_window`) plus a short topic summary / student profile.
- **Reuse heavy outputs**: Generate the lesson plan and question bank once, save to `data/processed/`, and reuse.
- **Free grading**: Grade MCQs with plain Python code. Use a stronger model only for hard doubts and written answers.
- **Bounded output & `429` safety**: Cap `max_output_tokens`, support clean fallback when a provider rate-limits, and log tokens **per agent + provider**. Target metric: cost per 30-minute session.

## Handwritten Whiteboard & Voice Rules
- Teacher returns **text-only structured lesson blocks** (never paid image or audio APIs):
  - `speech`: natural spoken sentences
  - `board_steps`: ordered lines, formulas, and diagram commands to write/draw step by step
  - `citations`: PDF page numbers
- **Free handwriting feel (100% in browser, $0 extra API cost):**
  - Open-source handwritten fonts (`Kalam`, `Caveat`, or `Architects Daughter`)
  - Stroke-by-stroke / left-to-right text reveal with a moving glowing pen/chalk tip
  - Hand-drawn sketches via **Mermaid `look: "handDrawn"`** and/or **`Rough.js`** (~9 KB, free MIT)
- **Voice sync (free browser Web Speech API first):**
  - Speech synthesis reads each `speech` sentence aloud in sync with its matching `board_step` (with pause/replay/speed controls)
  - Speech recognition lets the student interrupt by mic, keeping typed input as a fallback
- **Safe fallback**: If a diagram fails to render, show the written board notes and play voice anyway.
- **UI order**: Build and test the text/chat multi-agent core first; add the animated handwriting + voice sync layer once the core works.

## UI Style
- Claude-inspired dark smartboard theme: near-black/charcoal backgrounds, warm off-white "chalk" text, subtle dark borders.
- Accent color: warm Claude-style orange/terracotta (`#D97757`) for buttons, glowing pen tip, highlights, active speaker badges, and diagram accents.
- Clean, minimal layout: whiteboard stage + multi-agent group chat panel (with toggle to show/hide internal agent reviews).

## Plan (one step per day)
1. ✅ Repo setup, folders, config, `.gitignore`, README
2. ✅ Load a PDF and split it into chunks (`src/ingestion/pdf_loader.py`)
3. Embeddings and search in Chroma (`src/storage/`)
4. Per-agent LLM router (default `[llm]` + `[llm.agents.*]`, Gemini/Groq/Ollama-ready, `429` handling) + token/cost logging per agent & provider
5. Shared `ClassroomState` message bus + Coordinator guardrails (`max_review_rounds`, rolling window)
6. Teacher agent (grounded explanations + structured `speech` / `board_steps` / `citations` JSON)
7. Classmate agent + bounded **Teacher ↔ Classmate** collaboration loop
8. Examiner agent + **Examiner ↔ Teacher** grounding check + saved question bank + code-based MCQ grading
9. FastAPI backend + minimal dark/orange **HTML/JS multi-agent chat UI** (upload PDF, watch agents talk, jump in, take quiz)
10. Test the multi-agent text version end to end and fix bugs
11. SQLite student progress, weak topics & chat history
12. Mentor agent + re-teach logic (below 60% → new analogy + board plan)
13. Planner agent + **Mentor ↔ Planner** pacing loop
14. Full LangGraph workflow wiring all 5 agents cleanly
15. Written-answer grading (using `strong_model`)
16. Session cost & token report per agent and provider
17. Tests, cleanup and demo README
18. Handwritten whiteboard canvas: dark charcoal board, `Kalam` font, left-to-right writing reveal + moving `#D97757` pen tip
19. Hand-drawn diagrams: render Teacher's **Mermaid `handDrawn`** and/or **`Rough.js`** shapes step by step (with plain-text fallback)
20. Voice output: browser `speechSynthesis` reads `speech` lines aloud with pause/replay/speed controls
21. Voice input: interrupt or ask doubts by mic (browser Speech Recognition), keeping typing as fallback
22. Live sync + Classmate board annotations: highlight/write each `board_step` while voice speaks, and append quick board corrections during agent discussions

Split any step that is too big for one day.

## Rules for the coding agent
1. At the start, read this file and PROGRESS.md (create it if missing).
2. Do only ONE small step each day. Do not jump ahead.
3. Run and test it before saying it is done. Say clearly if something fails.
4. Then explain in simple words:
   - What you built today and which files changed
   - How it works and why you did it that way
   - How I can run it
   - What comes next
5. Ask me 2 short questions to check that I understood.
6. Commit and push ONLY when I say "push". Never force push.
7. After a push, record the date and work done in PROGRESS.md and include it in that push.
8. Never commit API keys or .env files.
9. Ask before adding a paid service or changing the stack.
