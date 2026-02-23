"""Test fixtures — SYNTHETIC DATA ONLY. No real PHI."""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture
def synthetic_patient_fhir() -> dict:
    """Synthetic FHIR Patient resource for testing."""
    return {
        "resourceType": "Patient",
        "id": "synthetic-patient-001",
        "gender": "male",
        "birthDate": "1965-01-01",  # Synthetic
        "name": [{"family": "TestPatient", "given": ["Synthetic"]}],
    }


@pytest.fixture
def synthetic_conditions_fhir() -> list[dict]:
    """Synthetic FHIR Condition resources — rare hematologic cases."""
    return [
        {
            "resourceType": "Condition",
            "id": "cond-001",
            "subject": {"reference": "Patient/synthetic-patient-001"},
            "code": {
                "coding": [{
                    "system": "http://hl7.org/fhir/sid/icd-10",
                    "code": "D76.1",
                    "display": "Hemophagocytic lymphohistiocytosis"
                }]
            },
            "clinicalStatus": {
                "coding": [{"code": "active"}]
            }
        }
    ]


@pytest.fixture
def synthetic_observations_fhir() -> list[dict]:
    """Synthetic FHIR Observation resources with extreme lab values."""
    return [
        {
            "resourceType": "Observation",
            "id": "obs-001",
            "status": "final",
            "code": {
                "coding": [{"display": "Ferritin"}],
                "text": "Ferritin"
            },
            "valueQuantity": {"value": 85000.0, "unit": "ng/mL"}
        },
        {
            "resourceType": "Observation",
            "id": "obs-002",
            "status": "final",
            "code": {
                "coding": [{"display": "Ferritin"}],
                "text": "Ferritin"
            },
            "valueQuantity": {"value": 90000.0, "unit": "ng/mL"}
        },
        {
            "resourceType": "Observation",
            "id": "obs-003",
            "status": "final",
            "code": {
                "coding": [{"display": "Ferritin"}],
                "text": "Ferritin"
            },
            "valueQuantity": {"value": 500000.0, "unit": "ng/mL"}  # Extreme outlier
        },
    ]


@pytest.fixture
async def async_client():
    """Async test client for FastAPI."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client
