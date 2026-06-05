"""Second-life grading from SOH and stress signals."""
from __future__ import annotations

from typing import Any

from models.second_life import match_second_life


def compute_grade(soh_pct: float, features: dict[str, float]) -> dict[str, Any]:
    thermal_penalty = 1 if features.get("max_temp_c", 25) > 40 else 0
    c_rate_penalty = 1 if features.get("max_c_rate", 1) > 2 else 0
    effective_soh = soh_pct - (thermal_penalty + c_rate_penalty) * 2

    if effective_soh >= 80:
        grade = "A"
    elif effective_soh >= 70:
        grade = "B"
    elif effective_soh >= 60:
        grade = "C"
    else:
        grade = "R"

    route = match_second_life(grade)
    return {
        "grade": grade,
        "effective_soh": round(effective_soh, 2),
        "second_life_use": route["application"],
        "estimated_value_usd": route["value_usd"],
        "recommendation": route["recommendation"],
    }
