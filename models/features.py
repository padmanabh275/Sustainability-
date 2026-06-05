"""Feature extraction from battery cycle history."""
from __future__ import annotations

from typing import Any


def extract_cycle_features(cycles: list[dict[str, Any]]) -> dict[str, float]:
    if not cycles:
        return {
            "initial_capacity_ah": 0.0,
            "current_capacity_ah": 0.0,
            "capacity_fade_rate": 0.0,
            "max_temp_c": 0.0,
            "avg_temp_c": 0.0,
            "max_c_rate": 0.0,
            "cycle_count": 0,
            "resistance_growth_pct": 0.0,
        }

    capacities = [float(c.get("capacity_ah", 0) or 0) for c in cycles]
    temps = [float(c.get("temp_c", 25) or 25) for c in cycles]
    c_rates = [float(c.get("c_rate", 1.0) or 1.0) for c in cycles]
    resistances = [float(c.get("resistance_mohm", 50) or 50) for c in cycles]

    initial = capacities[0] if capacities[0] > 0 else 2.0
    current = capacities[-1]
    fade_rate = (initial - current) / max(len(cycles), 1)
    r0 = resistances[0] if resistances else 50.0
    r_last = resistances[-1] if resistances else r0
    resistance_growth = ((r_last - r0) / max(r0, 1e-6)) * 100

    return {
        "initial_capacity_ah": initial,
        "current_capacity_ah": current,
        "capacity_fade_rate": fade_rate,
        "max_temp_c": max(temps),
        "avg_temp_c": sum(temps) / len(temps),
        "max_c_rate": max(c_rates),
        "cycle_count": len(cycles),
        "resistance_growth_pct": resistance_growth,
    }


def capacity_fade_series(cycles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "cycle": int(c.get("cycle", i + 1)),
            "capacity_ah": round(float(c.get("capacity_ah", 0) or 0), 4),
            "soh_pct": round(float(c.get("soh_pct", 0) or 0), 2),
        }
        for i, c in enumerate(cycles)
    ]


def degradation_factors(features: dict[str, float]) -> list[dict[str, Any]]:
    cycle_stress = min(100, features.get("capacity_fade_rate", 0) * 200)
    thermal_stress = min(100, max(0, (features.get("max_temp_c", 25) - 25) * 3))
    c_rate_stress = min(100, features.get("max_c_rate", 1) * 25)
    calendar_stress = min(100, features.get("cycle_count", 0) / 20)
    return [
        {"factor": "Cycle", "impact": round(cycle_stress, 1)},
        {"factor": "Thermal", "impact": round(thermal_stress, 1)},
        {"factor": "C-rate", "impact": round(c_rate_stress, 1)},
        {"factor": "Calendar", "impact": round(calendar_stress, 1)},
    ]
