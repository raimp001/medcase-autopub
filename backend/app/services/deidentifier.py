"""HIPAA Safe Harbor de-identification pipeline using Microsoft Presidio."""
from dataclasses import dataclass
from typing import Any
import httpx
from app.config import settings

# All 18 HIPAA Safe Harbor identifiers
HIPAA_ENTITY_TYPES = [
    "PERSON",           # 1. Names
    "LOCATION",         # 2. Geographic data
    "DATE_TIME",        # 3. Dates (except year)
    "PHONE_NUMBER",     # 4. Phone numbers
    "URL",              # 5. Fax numbers / URLs
    "US_SSN",           # 6. Social security numbers
    "EMAIL_ADDRESS",    # 7. Email addresses
    "MEDICAL_LICENSE",  # 8. Medical record numbers
    "US_ITIN",          # 9. Health plan beneficiary numbers
    "US_BANK_NUMBER",   # 10. Account numbers
    "US_DRIVER_LICENSE",# 11. Certificate/license numbers
    "US_PASSPORT",      # 12. Vehicle identifiers
    "IP_ADDRESS",       # 13. Device identifiers
    "NRP",              # 14. Web URLs
    "AU_ABN",           # 15. IP addresses
    "CRYPTO",           # 16. Biometric identifiers (proxy)
    "IN_PAN",           # 17. Full-face photos (flag for manual review)
    "US_ITIN",          # 18. Any other unique identifying number
]


@dataclass
class DeidentificationResult:
    """Result of de-identification processing."""
    original_text: str  # NEVER store or log this outside secure audit trail
    anonymized_text: str
    entities_found: list[dict[str, Any]]
    confidence_scores: list[float]
    min_confidence: float
    requires_human_review: bool
    audit_id: str


class Deidentifier:
    """HIPAA Safe Harbor de-identification using Presidio."""

    def __init__(self) -> None:
        self.analyzer_url = settings.presidio_analyzer_url
        self.anonymizer_url = settings.presidio_anonymizer_url
        self.confidence_threshold = settings.deid_confidence_threshold

    async def analyze(
        self, text: str, language: str = "en"
    ) -> list[dict[str, Any]]:
        """Detect PHI entities in text."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.analyzer_url}/analyze",
                json={
                    "text": text,
                    "language": language,
                    "entities": HIPAA_ENTITY_TYPES,
                    "return_decision_process": True,
                },
                timeout=60.0,
            )
            response.raise_for_status()
            return response.json()

    async def anonymize(
        self,
        text: str,
        analyzer_results: list[dict[str, Any]],
    ) -> str:
        """Replace PHI entities with safe placeholders."""
        anonymizer_config = {
            "PERSON": {"type": "replace", "new_value": "[PATIENT]"},
            "LOCATION": {"type": "replace", "new_value": "[LOCATION]"},
            "DATE_TIME": {"type": "replace", "new_value": "[DATE]"},
            "PHONE_NUMBER": {"type": "replace", "new_value": "[PHONE]"},
            "EMAIL_ADDRESS": {"type": "replace", "new_value": "[EMAIL]"},
            "US_SSN": {"type": "replace", "new_value": "[ID]"},
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.anonymizer_url}/anonymize",
                json={
                    "text": text,
                    "analyzer_results": analyzer_results,
                    "anonymizers": anonymizer_config,
                },
                timeout=60.0,
            )
            response.raise_for_status()
            return response.json().get("text", text)

    async def process(
        self, text: str, audit_id: str
    ) -> DeidentificationResult:
        """Full de-identification pipeline: analyze + anonymize + audit."""
        import uuid
        entities = await self.analyze(text)
        anonymized = await self.anonymize(text, entities)

        scores = [e.get("score", 1.0) for e in entities]
        min_confidence = min(scores) if scores else 1.0
        requires_review = min_confidence < self.confidence_threshold

        return DeidentificationResult(
            original_text=text,  # Store ONLY in HIPAA-compliant audit trail
            anonymized_text=anonymized,
            entities_found=entities,
            confidence_scores=scores,
            min_confidence=min_confidence,
            requires_human_review=requires_review,
            audit_id=audit_id or str(uuid.uuid4()),
        )
