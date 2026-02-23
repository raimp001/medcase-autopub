"""Rare case detection engine — ICD-10 rarity scoring + lab anomaly detection."""
from dataclasses import dataclass
from typing import Any
import statistics


@dataclass
class RarityScore:
    """Result of rarity scoring for a candidate case."""
    patient_id: str
    score: float  # 0-100, higher = rarer
    reasons: list[str]
    icd10_codes: list[str]
    anomalous_labs: list[str]
    meets_threshold: bool


# ICD-10 rarity index: codes with < 1 case report per 100,000 in PubMed
# This is a minimal seed — expand with full ICD-10 rarity database
RARE_ICD10_CODES: dict[str, float] = {
    "D89.82": 95.0,  # Autoimmune lymphoproliferative syndrome
    "C84.6": 90.0,   # Anaplastic large cell lymphoma, ALK-positive
    "D76.1": 92.0,   # Hemophagocytic lymphohistiocytosis
    "C91.4": 88.0,   # Hairy cell leukemia
    "M31.1": 85.0,   # Thrombotic microangiopathy
    "D57.0": 70.0,   # HbSS disease with crisis
    "C96.0": 94.0,   # Multifocal and multisystemic Langerhans-cell histiocytosis
    "D47.Z1": 89.0,  # Post-transplant lymphoproliferative disorder
}


class RareCaseDetector:
    """Scores inpatient cases for publication worthiness."""

    RARITY_THRESHOLD: float = 75.0  # Cases scoring above this are flagged

    def score_case(
        self,
        patient_id: str,
        conditions: list[dict[str, Any]],
        observations: list[dict[str, Any]],
    ) -> RarityScore:
        """Compute a composite rarity score from diagnoses and lab values."""
        reasons: list[str] = []
        icd10_codes: list[str] = []
        anomalous_labs: list[str] = []
        score: float = 0.0

        # ICD-10 rarity scoring
        for condition in conditions:
            for coding in condition.get("code", {}).get("coding", []):
                code = coding.get("code", "")
                if code in RARE_ICD10_CODES:
                    rarity = RARE_ICD10_CODES[code]
                    score = max(score, rarity)
                    icd10_codes.append(code)
                    reasons.append(
                        f"Rare diagnosis: {coding.get('display', code)} "
                        f"(rarity score: {rarity})"
                    )

        # Lab anomaly detection (Z-score based)
        lab_values = self._extract_numeric_labs(observations)
        anomalous = self._detect_lab_anomalies(lab_values)
        if anomalous:
            score = max(score, score + min(len(anomalous) * 5, 20))
            anomalous_labs = [name for name, _ in anomalous]
            for name, zscore in anomalous:
                reasons.append(f"Extreme lab value: {name} (Z-score: {zscore:.1f})")

        # Multiple rare conditions compound the score
        if len(icd10_codes) > 1:
            score = min(score + 10, 100)
            reasons.append(f"Multiple rare co-diagnoses: {len(icd10_codes)} rare ICD-10 codes")

        return RarityScore(
            patient_id=patient_id,
            score=round(score, 2),
            reasons=reasons,
            icd10_codes=icd10_codes,
            anomalous_labs=anomalous_labs,
            meets_threshold=score >= self.RARITY_THRESHOLD,
        )

    def _extract_numeric_labs(
        self, observations: list[dict[str, Any]]
    ) -> dict[str, list[float]]:
        """Extract numeric lab values grouped by test name."""
        labs: dict[str, list[float]] = {}
        for obs in observations:
            name = (
                obs.get("code", {}).get("coding", [{}])[0].get("display")
                or obs.get("code", {}).get("text", "unknown")
            )
            value_qty = obs.get("valueQuantity", {})
            if value_qty and "value" in value_qty:
                labs.setdefault(name, []).append(float(value_qty["value"]))
        return labs

    def _detect_lab_anomalies(
        self,
        lab_values: dict[str, list[float]],
        z_threshold: float = 3.0,
    ) -> list[tuple[str, float]]:
        """Detect labs with extreme Z-scores relative to the patient's own series."""
        anomalies: list[tuple[str, float]] = []
        for name, values in lab_values.items():
            if len(values) < 3:
                continue  # Need at least 3 data points for meaningful Z-score
            mean = statistics.mean(values)
            stdev = statistics.stdev(values)
            if stdev == 0:
                continue
            for v in values:
                z = abs((v - mean) / stdev)
                if z >= z_threshold:
                    anomalies.append((name, z))
                    break  # Flag the test once, not every outlier value
        return anomalies
