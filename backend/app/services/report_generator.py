"""AI-powered case report generator using Claude API."""
from typing import Any
import anthropic
from app.config import settings

CARE_GUIDELINES_PROMPT = """
You are an expert medical writer generating a case report following CARE (CAse REport) guidelines.
This is a DRAFT for physician review — it must be clearly labeled as AI-generated.

Using the structured clinical data provided, generate a complete case report with these sections:

1. **Title**: Specific, informative, describes the unique aspect (max 12 words)
2. **Abstract** (200-250 words): Background, case presentation, discussion, conclusion
3. **Introduction** (150-200 words): Why this case is important, brief literature context
4. **Patient Information**: Age group, sex, relevant demographics (NO identifying information)
5. **Clinical Findings**: Presenting symptoms, physical exam findings
6. **Timeline**: Table format — Date offset (Day 0, Day 3, etc.), Event, Findings/Interventions
7. **Diagnostic Assessment**: Differential diagnosis, final diagnosis, diagnostic workup
8. **Therapeutic Interventions**: Treatments in chronological order
9. **Follow-up and Outcomes**: Clinical course, response to treatment, discharge/outcome
10. **Discussion** (300-400 words): Similar cases in literature, mechanisms, lessons learned
11. **Patient Perspective**: Brief section on patient experience (placeholder if not available)
12. **Informed Consent Statement**: "Written informed consent was obtained from the patient."

RULES:
- Mark this entire document: ⚠️ AI-GENERATED DRAFT — REQUIRES PHYSICIAN REVIEW AND VERIFICATION
- Use NO real patient identifiers — use "the patient" or "a [age]-year-old [sex]"
- Use relative dates only (Day 0 = admission, Day +3, etc.)
- Target 2500-3500 words total
- Format output as Markdown
- Insert [FIGURE PLACEHOLDER: describe image needed] where images would strengthen the report
- End with a References section with [PUBMED_CITATIONS] placeholder
"""


class ReportGenerator:
    """Generates CARE-guideline case reports from FHIR data using Claude."""

    def __init__(self) -> None:
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    def _format_fhir_context(self, case_data: dict[str, Any]) -> str:
        """Convert FHIR resources into a structured text context for Claude."""
        conditions = [
            c.get("code", {}).get("coding", [{}])[0].get("display", "Unknown")
            for c in case_data.get("conditions", [])
        ]
        labs = [
            f"{o.get('code', {}).get('text', 'Unknown')}: "
            f"{o.get('valueQuantity', {}).get('value', 'N/A')} "
            f"{o.get('valueQuantity', {}).get('unit', '')}"
            for o in case_data.get("observations", [])[:30]  # Limit context size
        ]
        meds = [
            m.get("medicationCodeableConcept", {}).get("text", "Unknown")
            for m in case_data.get("medications", [])
        ]
        procedures = [
            p.get("code", {}).get("text", "Unknown")
            for p in case_data.get("procedures", [])
        ]
        reports = [
            f"{r.get('code', {}).get('text', 'Report')}: "
            f"{r.get('conclusion', 'See narrative')}"
            for r in case_data.get("diagnostic_reports", [])
        ]

        patient = case_data.get("patient", {})
        age_years = "[AGE REDACTED]"  # De-identified before this step
        sex = patient.get("gender", "unknown")

        return f"""CLINICAL DATA (DE-IDENTIFIED):

Patient: {age_years}-year-old {sex}

Diagnoses/Conditions:
{chr(10).join(f'- {c}' for c in conditions)}

Key Laboratory Values:
{chr(10).join(f'- {l}' for l in labs)}

Medications:
{chr(10).join(f'- {m}' for m in meds)}

Procedures:
{chr(10).join(f'- {p}' for p in procedures)}

Diagnostic Reports:
{chr(10).join(f'- {r}' for r in reports)}
"""

    async def generate_draft(
        self,
        case_data: dict[str, Any],
        rarity_reasons: list[str],
    ) -> str:
        """Generate a CARE-guideline case report draft."""
        context = self._format_fhir_context(case_data)
        rarity_context = "\n".join(f"- {r}" for r in rarity_reasons)

        message = self.client.messages.create(
            model=settings.claude_model,
            max_tokens=settings.claude_max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": f"""{CARE_GUIDELINES_PROMPT}

REASON THIS CASE IS NOTABLE:
{rarity_context}

{context}

Generate the complete case report now.""",
                }
            ],
        )
        return message.content[0].text
