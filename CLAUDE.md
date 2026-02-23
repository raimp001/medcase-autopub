# CLAUDE.md — AI Agent Instructions for MedCase AutoPub

## Project Overview

This is a **HIPAA-adjacent** medical informatics project. You are helping build an automated pipeline for medical case report identification, drafting, consent, de-identification, and journal publication. Read `PRD.md` fully before writing any code.

---

## Stack & Commands

```bash
# Backend (FastAPI)
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload           # Dev server: http://localhost:8000
pytest tests/ -v                        # Run all tests
pytest tests/ -v --cov=app             # With coverage
mypy app/                               # Type checking
ruff check app/                         # Linting
ruff format app/                        # Formatting

# Frontend (Next.js)
cd frontend
pnpm install
pnpm dev                                # Dev server: http://localhost:3000
pnpm type-check                         # TypeScript check
pnpm test                               # Jest tests
pnpm lint                               # ESLint

# Docker (full stack)
docker compose up -d                    # Start all services
docker compose down                     # Stop all services
docker compose logs -f backend          # Follow backend logs
```

---

## Coding Rules (MANDATORY)

1. **Never commit PHI** — no real patient data, names, MRNs, or dates in code, tests, or fixtures. Use synthetic data only.
2. **Type hints required** on all Python functions. MyPy must pass.
3. **Tests required** for every new service function (pytest). Coverage must not drop below 80%.
4. **Async by default** — use `async def` for all FastAPI route handlers and I/O operations.
5. **Pydantic models** for all request/response schemas.
6. **Environment variables** for all secrets — never hardcode API keys, credentials, or connection strings.
7. **FHIR resources** must conform to R4 specification (hl7.fhir.r4.core).
8. **One task per commit** — small, focused commits with descriptive messages following Conventional Commits format.

---

## Architecture Decisions

- **FastAPI** over Django: async-first, OpenAPI auto-docs, better for microservice-style FHIR integration
- **Celery + Redis** for async tasks: case detection jobs, AI drafting, de-identification (never block the API)
- **Presidio** for de-identification: battle-tested by Microsoft, customizable NLP entities
- **Claude API** for case report generation (not OpenAI): superior long-form medical narrative, better instruction following
- **PostgreSQL** with SQLAlchemy async ORM
- **SMART on FHIR** for EMR integration: institution-agnostic, Epic/Cerner compatible

---

## Directory Structure

```
backend/
  app/
    main.py               # FastAPI app factory
    config.py             # Settings (pydantic-settings)
    database.py           # Async SQLAlchemy engine
    models/               # SQLAlchemy ORM models
    schemas/              # Pydantic request/response models
    routers/              # FastAPI routers (one per module)
      cases.py            # Case detection & management
      consent.py          # IRB & consent workflow
      reports.py          # Case report drafting
      review.py           # Physician review portal
      publish.py          # Publication pipeline
    services/             # Business logic (no FastAPI deps)
      fhir_client.py      # SMART on FHIR API client
      rare_case_detector.py  # Rarity scoring engine
      report_generator.py    # AI case report drafting
      deidentifier.py        # Presidio de-identification
      consent_manager.py     # Consent workflow logic
      publisher.py           # Journal submission
      pubmed_client.py       # PubMed API for citations
    tasks/                # Celery async tasks
      detection_tasks.py
      generation_tasks.py
      consent_tasks.py
  tests/
    conftest.py           # Fixtures (synthetic FHIR data)
    test_rare_case_detector.py
    test_report_generator.py
    test_deidentifier.py
    test_consent_manager.py
frontend/
  src/
    app/                  # Next.js App Router
    components/
      CaseDashboard.tsx
      ReportEditor.tsx
      ConsentForm.tsx
      PublishPipeline.tsx
    lib/
      fhir.ts             # FHIR R4 type helpers
      api.ts              # Backend API client
```

---

## Task Execution Rules for Ralph Loop

1. Read `progress.txt` at the start of every loop iteration
2. Pick the **first incomplete task** from PRD.md (P0 first, then P1, then P2)
3. Implement **only that one task** — do not scope creep
4. Run `pytest tests/ -v && mypy app/ && ruff check app/` — fix any failures before committing
5. Commit with message: `feat(module): US-XXX description`
6. Update `progress.txt` with ✅ next to completed task
7. If blocked (missing env var, unclear requirement), write a `BLOCKER.md` note and skip to next task
8. Output `<promise>COMPLETE</promise>` only when ALL P0 tasks are complete

---

## Security Reminders

- All endpoints require JWT authentication (SMART on FHIR token)
- PHI must never appear in logs — use `[REDACTED]` for any patient identifiers in log messages
- De-identification must run BEFORE any case data leaves the backend
- Patient consent status must be verified before EVERY operation that accesses their data
