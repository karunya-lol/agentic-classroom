# Agentic Classroom: project brief

## Goal
A team of AI agents that teaches from a student's own notes. First make it work properly for ONE student. API cost must stay low.

## Agents (separate prompts, only one runs at a time)
| Agent | Job |
|---|---|
| Planner | Turns the notes or syllabus into a lesson path |
| Teacher | Explains one concept at a time, using only the notes |
| Classmate | Asks doubts, or makes a mistake for the student to correct |
| Examiner | Asks questions and grades answers |
| Mentor | Tracks weak topics and decides: revise or move on |

Flow: upload notes > plan > teach > classmate > test > update progress. Score below 60%: teach again in a different way.

## Stack
Python, LangGraph, FastAPI, Chroma, SQLite, Streamlit, a local embedding model. Cheap LLM by default (Ollama or a free tier while developing). Model and provider must be changeable in one config file.

## Cost rules
- Choose the next agent with plain code, not an LLM call.
- Send only 3-4 relevant chunks of the notes.
- Keep the last few messages plus a short student profile.
- Generate the lesson plan and question bank once, save and reuse them.
- Grade MCQs with code. Use a stronger model only for hard doubts and written answers.
- Limit output length.
- Log tokens per agent. Target metric: cost per 30-minute session.

## Plan (one step per day)
1. Repo setup, folders, config, .gitignore, README
2. Load a PDF and split it into chunks
3. Embeddings and search in Chroma
4. LLM wrapper with token logging
5. Teacher agent
6. Question bank generation and saving
7. Examiner agent and MCQ grading
8. Streamlit page: upload, learn, quiz
9. Test the basic version end to end and fix bugs
10. SQLite student progress
11. Mentor and re-teach logic
12. LangGraph flow joining the agents
13. FastAPI backend
14. Planner agent
15. Classmate agent
16. Written-answer grading
17. Cost report per session
18. Tests, cleanup and demo README
19. Whiteboard: Teacher returns a short Mermaid diagram with the explanation; show it on the page
20. Voice output: read explanations aloud with the browser's speech synthesis
21. Voice input: ask doubts by mic (browser speech recognition), keep typing as a fallback
22. Sync: highlight or reveal the diagram step by step while the voice explains
Split any step that is too big for one day.

## Whiteboard and voice rules
- Add them only after the text version works.
- Use free browser features first; no paid speech or image APIs without asking.
- The model outputs diagram text, never images.
- If a diagram fails to render, show the text explanation anyway.
- If Streamlit cannot handle these well, propose a small HTML/JavaScript page on FastAPI before changing.

## UI style
- Claude-inspired dark theme: near-black/charcoal backgrounds, warm off-white text, subtle dark borders.
- Accent color: warm Claude-style orange/terracotta (e.g. `#D97757`) for buttons, highlights, active states, and diagram accents.
- Clean, minimal, readable layout (to be applied starting in Step 8 — do not build UI early).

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
