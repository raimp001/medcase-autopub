# AGENTS.md — Multi-Agent Orchestration

This file defines how autonomous AI agents (Copilot, Claude Code, etc.) should coordinate on this repository.

## Agent Roles

| Agent | Scope | Files |
|---|---|---|
| `backend-agent` | FastAPI services, Celery tasks, tests | `backend/` |
| `frontend-agent` | Next.js components, Tailwind, TypeScript | `frontend/` |
| `infra-agent` | Docker, CI/CD, deployment configs | `docker-compose.yml`, `.github/` |
| `review-agent` | Code review only — no writes | All files |

## Coordination Rules

- Each agent works from a separate branch: `agent/backend-*`, `agent/frontend-*`
- Agents MUST read `CLAUDE.md` before writing any code
- Agents MUST read `progress.txt` before starting work
- Agents MUST NOT modify `PRD.md` — that is a human document
- Agents MUST run all tests and type checks before committing
- Agents signal completion with `<promise>COMPLETE</promise>` in progress.txt

## Synthetic Test Data

All synthetic FHIR test fixtures live in `backend/tests/fixtures/synthetic_fhir/`.
NEVER use real patient data. Generate synthetic patients using `scripts/generate_synthetic_patients.py`.
