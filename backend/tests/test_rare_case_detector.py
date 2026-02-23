"""Unit tests for rare case detection engine."""
import pytest
from app.services.rare_case_detector import RareCaseDetector


def test_rare_icd10_detected(synthetic_conditions_fhir, synthetic_observations_fhir):
    """HLH (D76.1) should score above threshold."""
    detector = RareCaseDetector()
    result = detector.score_case(
        patient_id="synthetic-001",
        conditions=synthetic_conditions_fhir,
        observations=synthetic_observations_fhir,
    )
    assert result.score >= RareCaseDetector.RARITY_THRESHOLD
    assert result.meets_threshold is True
    assert "D76.1" in result.icd10_codes
    assert len(result.reasons) > 0


def test_common_condition_not_flagged():
    """Hypertension should NOT score above threshold."""
    detector = RareCaseDetector()
    common_condition = [{
        "code": {
            "coding": [{"code": "I10", "display": "Essential hypertension"}]
        }
    }]
    result = detector.score_case(
        patient_id="synthetic-002",
        conditions=common_condition,
        observations=[],
    )
    assert result.meets_threshold is False
    assert result.score < RareCaseDetector.RARITY_THRESHOLD


def test_extreme_lab_value_increases_score(synthetic_observations_fhir):
    """Ferritin of 500,000 should be flagged as anomalous."""
    detector = RareCaseDetector()
    result = detector.score_case(
        patient_id="synthetic-003",
        conditions=[],
        observations=synthetic_observations_fhir,
    )
    assert len(result.anomalous_labs) > 0
    assert "Ferritin" in result.anomalous_labs


def test_score_capped_at_100(synthetic_conditions_fhir, synthetic_observations_fhir):
    """Score should never exceed 100."""
    detector = RareCaseDetector()
    result = detector.score_case(
        patient_id="synthetic-004",
        conditions=synthetic_conditions_fhir * 5,  # Many rare conditions
        observations=synthetic_observations_fhir,
    )
    assert result.score <= 100.0
