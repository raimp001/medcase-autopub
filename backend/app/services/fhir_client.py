"""SMART on FHIR R4 API client."""
from typing import Any
import httpx
from app.config import settings


class FHIRClient:
    """Async FHIR R4 client with SMART on FHIR authorization."""

    def __init__(self, access_token: str) -> None:
        self.base_url = settings.fhir_base_url.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/fhir+json",
        }

    async def get_resource(
        self, resource_type: str, resource_id: str
    ) -> dict[str, Any]:
        """Fetch a single FHIR resource by type and ID."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/{resource_type}/{resource_id}",
                headers=self.headers,
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def search_resources(
        self, resource_type: str, params: dict[str, str]
    ) -> dict[str, Any]:
        """Search FHIR resources with query parameters. Returns a Bundle."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/{resource_type}",
                headers=self.headers,
                params=params,
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_patient(
        self, patient_id: str
    ) -> dict[str, Any]:
        """Fetch a Patient resource."""
        return await self.get_resource("Patient", patient_id)

    async def get_conditions(
        self, patient_id: str
    ) -> list[dict[str, Any]]:
        """Fetch all Conditions for a patient."""
        bundle = await self.search_resources(
            "Condition", {"patient": patient_id, "_count": "100"}
        )
        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
            if entry.get("resource", {}).get("resourceType") == "Condition"
        ]

    async def get_observations(
        self, patient_id: str, category: str = "laboratory"
    ) -> list[dict[str, Any]]:
        """Fetch Observations (labs) for a patient."""
        bundle = await self.search_resources(
            "Observation",
            {"patient": patient_id, "category": category, "_count": "200"}
        )
        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
            if entry.get("resource", {}).get("resourceType") == "Observation"
        ]

    async def get_medications(
        self, patient_id: str
    ) -> list[dict[str, Any]]:
        """Fetch MedicationRequests for a patient."""
        bundle = await self.search_resources(
            "MedicationRequest",
            {"patient": patient_id, "_count": "100"}
        )
        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
        ]

    async def get_procedures(
        self, patient_id: str
    ) -> list[dict[str, Any]]:
        """Fetch Procedures for a patient."""
        bundle = await self.search_resources(
            "Procedure", {"patient": patient_id, "_count": "100"}
        )
        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
        ]

    async def get_diagnostic_reports(
        self, patient_id: str
    ) -> list[dict[str, Any]]:
        """Fetch DiagnosticReports (path, imaging) for a patient."""
        bundle = await self.search_resources(
            "DiagnosticReport", {"patient": patient_id, "_count": "50"}
        )
        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
        ]

    async def get_full_case_context(
        self, patient_id: str
    ) -> dict[str, Any]:
        """Aggregate all FHIR resources needed for case report generation."""
        patient, conditions, observations, medications, procedures, reports = (
            await self.get_patient(patient_id),
            await self.get_conditions(patient_id),
            await self.get_observations(patient_id),
            await self.get_medications(patient_id),
            await self.get_procedures(patient_id),
            await self.get_diagnostic_reports(patient_id),
        )
        return {
            "patient": patient,
            "conditions": conditions,
            "observations": observations,
            "medications": medications,
            "procedures": procedures,
            "diagnostic_reports": reports,
        }
