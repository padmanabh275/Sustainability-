"""SOH prediction from cycle features."""
from __future__ import annotations

from typing import Any

from models.features import extract_cycle_features


def predict_soh(cycles: list[dict[str, Any]]) -> dict[str, Any]:
    features = extract_cycle_features(cycles)
    initial = features["initial_capacity_ah"] or 2.0
    current = features["current_capacity_ah"]
    base_soh = (current / initial) * 100 if initial > 0 else 0.0

    # Correct for resistance and thermal stress
    resistance_penalty = min(8.0, features["resistance_growth_pct"] * 0.05)
    thermal_penalty = min(5.0, max(0, features["max_temp_c"] - 35) * 0.3)
    soh_pct = max(0.0, min(100.0, base_soh - resistance_penalty - thermal_penalty))

    uncertainty = 2.5 + (features["max_c_rate"] * 0.5)
    return {
        "soh_pct": round(soh_pct, 2),
        "soh_low": round(max(0, soh_pct - uncertainty), 2),
        "soh_high": round(min(100, soh_pct + uncertainty), 2),
        "features": features,
    }
