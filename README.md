# MedCase AutoPub 🏥📄

> **AI-powered pipeline:** EMR rare case detection → patient portal consent → auto de-identification → physician review → journal submission → DOI back into the chart.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green.svg)](https://fastapi.tiangolo.com/)

## The Problem

Rare, instructive medical cases occur every day in academic medical centers — but 90%+ never reach publication. The bottleneck isn't clinical insight; it's the **workflow friction**:

- Fellows forget cases after rotating off service
- Consent is manual, paper-based, and often never obtained
- De-identification is tedious and legally risky
- Formatting for journals takes hours
- Submission tracking is a spreadsheet nightmare

## The Solution

MedCase AutoPub integrates directly into the EMR (SMART on FHIR / Epic) and automates the entire pipeline:

```
[EMR] → [Rare Case Detector] → [AI Draft] → [Patient Portal Consent]
  → [De-identification] → [Physician Review] → [Journal Submission] → [DOI → EMR]
```

## Key Features

| Module | What it does |
|---|---|
| 🔍 Case Detector | Nightly FHIR queries; ICD-10 rarity scoring + lab anomaly detection |
| 🤖 AI Drafter | CARE-guideline case report from structured FHIR data (Claude API) |
| 📋 IRB/Consent | Auto-populates IRB template; delivers e-consent to patient portal |
| 🔒 De-identifier | HIPAA Safe Harbor PHI stripping via Microsoft Presidio |
| ✍️ Review Portal | Web editor with tracked changes, co-author invites, ORCID integration |
| 📬 Publisher | Journal recommendation + auto-format + API submission (NCBI, Elsevier, etc.) |
| 🔄 EMR Feedback | DOI written back to chart; future similar cases auto-flagged |

## Tech Stack

- **Backend**: Python 3.12 + FastAPI + Celery + Redis
- **Database**: PostgreSQL 16
- **AI**: Anthropic Claude API (case report generation)
- **EMR Integration**: SMART on FHIR R4 (Epic, Cerner)
- **De-identification**: Microsoft Presidio
- **Frontend**: Next.js 14 + TypeScript + Tailwind CSS
- **Auth**: OAuth 2.0 / SMART on FHIR
- **Infrastructure**: Docker + Docker Compose (HIPAA-ready)

## Quick Start

```bash
git clone https://github.com/raimp001/medcase-autopub
cd medcase-autopub
cp .env.example .env        # fill in your keys
docker compose up -d
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

## Development with Ralph Loop (Agentic)

This project uses the **Ralph Wiggum technique** for autonomous coding:

```bash
# Run one task at a time (supervised)
bash scripts/ralph-once.sh

# Run overnight autonomously (full PRD loop)
bash scripts/ralph-loop.sh
```

See [`PRD.md`](./PRD.md) for full product requirements and [`CLAUDE.md`](./CLAUDE.md) for AI agent instructions.

## Compliance

⚠️ **This system handles PHI (Protected Health Information).** Before deployment:
- Obtain HIPAA Business Associate Agreements (BAA) with all vendors
- Complete institutional IRB approval
- Perform penetration testing
- Engage your institution's CISO and compliance office

## License

MIT — See [LICENSE](./LICENSE)

---

*Built for Hematology/Oncology at OHSU. Designed to be institution-agnostic via SMART on FHIR.*
