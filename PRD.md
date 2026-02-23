# MedCase AutoPub — Product Requirements Document

**Version**: 1.0  
**Date**: 2026-02-22  
**Author**: @raimp001  
**Status**: Active Development

---

## 1. Vision

A HIPAA-compliant, AI-powered pipeline that automatically identifies rare or publishable medical cases from the EMR, drafts case reports following CARE guidelines, routes patient consent through the patient portal, de-identifies protected health information, routes for physician review, and auto-submits to target journals — closing the loop back into the EMR so future similar cases are instantly flagged.

---

## 2. Problem Statement

Rare and instructive medical cases occur daily in busy academic medical centers, but the path to publication is riddled with friction:

- Fellows rotate off service and forget publishable cases
- Consent is manual, paper-based, often never obtained
- IRB navigation is time-consuming for single case reports
- De-identification is tedious and legally risky without expertise
- Journal formatting takes 4–8 hours per manuscript
- Most publishable cases are lost to the literature forever

**Impact**: Academic departments lose productivity metrics, patients miss the chance to contribute to science, and the medical community loses rare clinical teaching material.

---

## 3. Solution Architecture

```
[EMR FHIR API]
      ↓
[Rare Case Detection Engine]  ← ICD-10 rarity DB + ML anomaly detection
      ↓
[AI Case Report Drafter]      ← Claude API + CARE guidelines + PubMed context
      ↓
[IRB Template Auto-fill]      ← Expedited review category determination
      ↓
[Patient Portal Consent]      ← SMART on FHIR → MyChart e-consent
      ↓  (if signed)
[De-identification Pipeline]  ← Presidio + HIPAA Safe Harbor
      ↓
[Physician Review Portal]     ← Web editor + co-author mgmt + ORCID
      ↓  (if approved)
[Publication Pipeline]        ← Journal match + format + API submit
      ↓
[DOI → EMR Feedback Loop]     ← Chart annotation + future case flagging
```

---

## 4. Users & Personas

| Persona | Role | Primary Need |
|---|---|---|
| Fellow (Primary Author) | H/O Fellow | Review AI drafts, add clinical nuance, minimal time investment |
| Attending (Senior Author) | Attending MD | Approve and oversee, get credit without heavy lifting |
| Patient | Subject | Understand their case is valuable, easy consent/decline |
| IRB Coordinator | Compliance | Receive pre-filled templates, track status |
| Research Coordinator | Admin | Dashboard visibility, track submissions |

---

## 5. Modules & Requirements

### Module 1: Rare Case Detection Engine

**Purpose**: Continuously monitor structured EMR data for publishable cases.

**Requirements**:
- [ ] FHIR R4 API integration (Epic SMART on FHIR OAuth 2.0)
- [ ] ICD-10 rarity scoring database (cross-referenced with PubMed publication frequency per diagnosis)
- [ ] Lab value anomaly detection (Z-score > 3.0 or outside 0.1–99.9th percentile)
- [ ] Clinical pathway deviation detection (unexpected ICU transfer, unusual med combinations)
- [ ] Configurable rarity threshold per department (default: top 15% rarest)
- [ ] Rule engine + lightweight ML anomaly detection (Isolation Forest)
- [ ] Daily digest email/notification to fellows on service
- [ ] 90-day suppression for dismissed cases

**Acceptance Criteria**:
- FHIR query runs nightly at 02:00 local time
- Cases with rarity score ≥ 85 appear in fellow dashboard within 4 hours
- Dashboard shows: masked MRN, diagnosis, rarity score, flagged reason, service date
- Case dismissed by fellow is not re-flagged for 90 days
- False positive rate < 20% (validated in pilot)

---

### Module 2: AI Case Report Drafter

**Purpose**: Convert structured FHIR data into a CARE-guideline-compliant case report draft.

**Requirements**:
- [ ] Extract FHIR resources: Patient (de-id'd), Condition, Observation, MedicationRequest, Procedure, DiagnosticReport, Encounter
- [ ] CARE guidelines structure: Title, Abstract, Introduction, Patient Info, Clinical Findings, Timeline, Diagnostic Assessment, Therapeutic Interventions, Follow-up, Discussion, Patient Perspective, Informed Consent
- [ ] Automatic clinical timeline table construction
- [ ] PubMed API search for 5–10 similar cases (auto-cited)
- [ ] Differential diagnosis documentation section
- [ ] Figure/image placeholder insertion with EMR image references
- [ ] Word count targeting per journal (2000–4000 words configurable)
- [ ] Output: Markdown + DOCX + PDF

**Acceptance Criteria**:
- Draft generated within 5 minutes of case flag
- CARE checklist compliance ≥ 90% of required items present
- PubMed citations auto-linked to DOIs
- Draft clearly marked "AI-GENERATED DRAFT — REQUIRES PHYSICIAN REVIEW"

---

### Module 3: IRB & Consent Workflow

**Purpose**: Automate IRB template generation and patient consent via portal.

**Requirements**:
- [ ] IRB template auto-population (case report expedited review category 45 CFR 46.110)
- [ ] Institutional IRB form templates (configurable per institution)
- [ ] SMART on FHIR patient portal consent delivery (MyChart / Epic Patient)
- [ ] Multi-language consent form support (English, Spanish minimum)
- [ ] E-signature capture with timestamp, IP logging, audit trail
- [ ] Consent withdrawal mechanism active until manuscript submission
- [ ] 21 CFR Part 11-compliant audit log
- [ ] Paper/mail fallback if patient lacks portal access
- [ ] Guardian consent pathway for minors (< 18)
- [ ] Legal/ethics review pathway for deceased patients
- [ ] Auto-expiry: if no consent within 60 days, archive case

**Acceptance Criteria**:
- Consent form delivered to patient portal within 24 hours of case flag
- Consent/decline captured with full audit trail
- Withdrawal possible up to 1 hour before final submission
- Paper fallback triggered automatically if portal inactive > 30 days

---

### Module 4: De-identification Pipeline

**Purpose**: HIPAA Safe Harbor PHI removal before any external sharing.

**Requirements**:
- [ ] HIPAA Safe Harbor (45 CFR §164.514(b)) — all 18 identifiers
- [ ] Microsoft Presidio NLP entity recognition (names, dates, locations, MRN, phone, etc.)
- [ ] Date shifting (consistent shift per patient, preserving relative timelines)
- [ ] Age generalization (exact age → age range for patients > 89)
- [ ] Geographic generalization (city/zip → region)
- [ ] Confidence scoring per entity; human review flagged if < 90%
- [ ] De-identification audit report generated per case
- [ ] Re-identification risk score < 0.04 (HIPAA Expert Determination standard)

**Acceptance Criteria**:
- Zero PHI detected by independent review in 99.9%+ of processed cases
- All 18 HIPAA identifiers addressed
- Audit report accessible to IRB coordinator
- High-risk cases flagged for expert determination review

---

### Module 5: Physician Review Portal

**Purpose**: Web-based interface for fellows and attendings to review, edit, and approve.

**Requirements**:
- [ ] Markdown/WYSIWYG editor with tracked changes (AI vs. human edits differentiated)
- [ ] AI suggestion accept/reject inline interface
- [ ] Co-author invitation (email) with ORCID integration
- [ ] Author order drag-and-drop
- [ ] CRediT taxonomy author contribution statement (auto-generated)
- [ ] Conflict of interest declaration form
- [ ] Submission checklist (journal-specific)
- [ ] Version history with diff view
- [ ] Comments/annotation system between co-authors
- [ ] "Ready to Submit" requires attending approval (two-click confirmation)

**Acceptance Criteria**:
- Editor loads case draft within 3 seconds
- Tracked changes clearly distinguish AI vs. human edits
- Co-author invitations delivered within 5 minutes
- Attending approval required before submission pipeline triggers

---

### Module 6: Publication Pipeline

**Purpose**: Format and submit manuscripts to journals; track status.

**Requirements**:
- [ ] Journal recommendation engine (specialty match + impact factor + open access + turnaround time)
- [ ] Auto-format for target journal style (AMA, APA, Vancouver, NLM)
- [ ] Cover letter generation (AI-drafted, editable)
- [ ] Submission API integration: NCBI/NLM, Elsevier Editorial Manager, BMJ, Wiley
- [ ] PDF submission fallback for journals without API
- [ ] Submission ID and status tracking
- [ ] Rejection handling: notify author + suggest 3 alternative journals
- [ ] Revision tracking and re-submission workflow
- [ ] DOI registration notification
- [ ] PubMed indexing status polling

**Acceptance Criteria**:
- Journal recommendation list generated within 10 seconds
- Formatted manuscript passes journal submission validator
- Submission status updated within 24 hours of journal system response
- DOI captured and stored on acceptance

---

### Module 7: EMR Feedback Loop

**Purpose**: Close the loop — published cases annotate the EMR and train future detection.

**Requirements**:
- [ ] Published DOI written to patient chart as structured note (FHIR DocumentReference)
- [ ] Future similar case similarity match (cosine similarity > 0.85 against published case embeddings)
- [ ] Department publication dashboard (cases flagged / consented / submitted / published)
- [ ] Fellow/attending productivity metrics (for academic APT/promotion)
- [ ] Optional integration with academic portfolio systems (FACETS, Digital Measures, Interfolio)
- [ ] Quarterly publication report email to division chief

---

## 6. User Stories (Prioritized)

### P0 — MVP (Sprint 1–3)

- [ ] **US-001**: As a fellow, I see a daily digest of flagged rare cases from my current service
- [ ] **US-002**: As a fellow, I can open a flagged case and read an AI-drafted case report stub
- [ ] **US-003**: As a patient, I receive a consent form in my MyChart when my case is flagged
- [ ] **US-004**: As a patient, I can digitally sign or decline consent from my portal
- [ ] **US-005**: As a fellow, I can edit and finalize a case report in the web editor
- [ ] **US-006**: As an attending, I can review and approve a case report for submission
- [ ] **US-007**: PHI is automatically stripped before any external sharing
- [ ] **US-008**: The system tracks consent status and only proceeds if signed

### P1 — Core Product (Sprint 4–6)

- [ ] **US-009**: The system auto-formats the manuscript for a selected journal
- [ ] **US-010**: Journal submission via API or PDF
- [ ] **US-011**: Published DOI is written back to the patient chart
- [ ] **US-012**: IRB template is auto-populated and routed to the coordinator
- [ ] **US-013**: PubMed literature is auto-cited in the draft
- [ ] **US-014**: Co-authors can be invited and contribute via the portal

### P2 — Growth (Sprint 7+)

- [ ] **US-015**: ML model improves rarity scoring using institutional historical data
- [ ] **US-016**: Department publication dashboard with APT metrics
- [ ] **US-017**: Multi-institutional federated case matching
- [ ] **US-018**: Integration with FACETS / Interfolio for promotion portfolios
- [ ] **US-019**: Patient receives a plain-language summary of their published case

---

## 7. Non-Functional Requirements

| Category | Requirement |
|---|---|
| Security | HIPAA, SOC 2 Type II roadmap, TLS 1.3, AES-256 at rest |
| Performance | Case draft generated < 5 min; portal loads < 3 sec |
| Availability | 99.9% uptime SLA for consent delivery |
| Scalability | Handle 10,000 inpatient encounters/day (large academic center) |
| Audit | All PHI access logged with user, timestamp, action |
| Compliance | 21 CFR Part 11, 45 CFR §164 (HIPAA), 45 CFR §46 (Common Rule) |

---

## 8. Edge Cases

- Patient lacks portal access → paper/mail consent fallback
- Patient is a minor → guardian consent workflow
- Emergency/deceased patient → legal/ethics review gate
- Case already published elsewhere → PubMed duplicate detection blocks workflow
- Fellow rotates off service → case auto-reassigned to incoming fellow
- IRB determines full (not expedited) review needed → pause workflow, notify coordinator
- Consent withdrawn after de-identification started → full data deletion with audit log
- Journal API down → PDF submission fallback with manual tracking
- Network PHI leak detection → automatic workflow halt + security alert

---

## 9. Success Metrics

| Metric | Baseline | Target (12 months) |
|---|---|---|
| Case reports published/month | ~2 (manual) | 15–20 |
| Time: detection → submission | 6–12 months | < 2 weeks |
| Patient consent rate | N/A | > 60% |
| De-identification accuracy | N/A | > 99.9% |
| Fellow active time per case | 8–12 hours | < 30 minutes |

---

## 10. Out of Scope (v1)

- Original research articles (this is case reports only)
- Video/multimedia case reports
- Multi-patient case series (requires different IRB pathway)
- Direct EHR write-back for non-Epic systems
- Patient financial/billing data
