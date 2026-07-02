# CareerPilot AI – Multi-Agent Internship & Placement Assistant

A true multi-agent system (not a chatbot, not a single-LLM wrapper) that
takes a student from resume upload to interview-ready, orchestrated via
LangGraph with 11 specialized agents sharing one workflow state.

This is being built incrementally, in working, tested slices — each slice
is real, running code, not a stub. **This response delivers Slice 1.**

## Slice 1 (this response) — ✅ built and tested

- Project structure (backend `app/{agents,models,schemas,services,routers,utils,core,ai,db}`, frontend skeleton)
- `app/core/config.py` — centralized settings, modular `LLM_PROVIDER` switch (anthropic/openai/gemini)
- `app/db/session.py` + full SQLAlchemy schema:
  - `User`, `Resume`, `Skill`, `Project`, `Job`, `Application` (+ `ApplicationStatus` enum)
  - `LearningPlan`, `CoverLetter`, `InterviewSession`, `PortfolioSuggestion`, `LinkedInContent`
- `app/ai/llm_client.py` — provider-agnostic LLM client (`AnthropicClient` implemented; OpenAI/Gemini stubbed, swap via config only)
- `app/agents/base.py` — `BaseAgent` contract (goal, memory, run) every agent implements
- `app/agents/graph_state.py` — `CareerPilotState`, the shared LangGraph state schema all 11 agents read/write
- **Agent 1 — Resume Analysis Agent** (`app/agents/resume_analysis_agent.py`), fully implemented:
  - PDF → text (`app/utils/pdf_parser.py`, PyMuPDF with pdfplumber fallback)
  - LLM structured extraction (skills/education/experience/projects/certifications) with a regex-based fallback if the LLM call fails
  - Deterministic, auditable ATS scoring heuristic (not LLM-based — reproducible for judges)
- JWT auth (`app/routers/auth.py`, `app/core/security.py`) — register/login/me
- Resume endpoints (`app/routers/resume.py`) — upload → runs Agent 1 → persists structured profile + normalized `Skill`/`Project` rows → supports resume version history
- `app/main.py` — FastAPI app wiring it all together, auto-creates tables on startup (SQLite, zero setup)

**Verified working end-to-end** via automated smoke test: register → login →
upload a real generated PDF resume → Agent 1 extracts structured JSON + ATS
score → data persisted and retrievable via `GET /api/v1/resumes`.

## How to run this slice

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # then add your ANTHROPIC_API_KEY
uvicorn app.main:app --reload
# → http://localhost:8000/api/docs for interactive Swagger UI
```

Try it:
1. `POST /api/v1/auth/register`
2. `POST /api/v1/auth/login` (form-encoded, get a bearer token)
3. `POST /api/v1/resumes/upload` (multipart PDF, with `Authorization: Bearer <token>`)

## Build plan for remaining slices

Say **"Continue"** and I'll build the next slice(s) in the same
tested, working style — no pseudo-code, no placeholders:

- **Slice 2**: Agent 2 (Skill Gap) + Agent 3 (Job Matching) + jobs router
- **Slice 3**: LangGraph orchestration graph wiring Agents 1→11 together + Agent 11 (Career Mentor, orchestrator)
- **Slice 4**: Agent 4 (Resume Optimization) + Agent 5 (Cover Letter, PDF output) + Agent 6 (Interview Coach)
- **Slice 5**: Agent 7 (Learning Planner) + Agent 8 (Portfolio Review) + Agent 9 (LinkedIn) + Agent 10 (Application Tracker/Kanban)
- **Slice 6+**: React + TypeScript + Tailwind + Framer Motion frontend — landing page, dashboard, sidebar, charts (Recharts: skill radar, ATS gauge, match %, learning timeline, readiness meter)
- **Final**: Docker Compose, seed data, demo script for judges

## Why this architecture wins on "true multi-agent" criteria

- Every agent is a real class implementing `BaseAgent.run(state)` — not a prompt template
- Agents share a single typed `CareerPilotState` via LangGraph, so later agents genuinely reason over earlier agents' structured outputs (e.g. Career Mentor reads all 10 other agents' results)
- LLM provider is fully decoupled — switching Claude → OpenAI → Gemini touches one file, zero agent code
- Deterministic, non-LLM scoring where it matters (ATS score) — auditable, not a black box
- Graceful degradation: if an LLM call fails, agents fall back rather than crashing the workflow
