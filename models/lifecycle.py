"""Lifecycle orchestrator chaining SOH → passport → disassembly → carbon."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from models.carbon import compute_carbon_report
from models.disassembly_planner import plan_disassembly
from models.passport_generator import generate_from_bom, passport_to_dict
from models.soh_predictor import predict_soh
from models.grading import compute_grade
from models.features import extract_cycle_features
from models.second_life import match_second_life
from schemas import VisualInspectionResult

ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = ROOT / "data"

GRADE_ORDER = ["A", "B", "C", "R"]


def _load_bom() -> dict[str, Any]:
    bom_path = DATA_ROOT / "sample_bom" / "ev_battery_pack.json"
    if bom_path.exists():
        return json.loads(bom_path.read_text(encoding="utf-8"))
    return {"component_id": "ev_battery_pack", "materials": [], "modules": []}


def _load_cycles(component_id: str) -> list[dict[str, Any]]:
    import adapters

    path = DATA_ROOT / component_id / "cycle_history.jsonl"
    if not path.exists():
        adapter = adapters.get(component_id)
        raw = adapter.fetch("soh")
        return raw.get("cycles", [])
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(ln) for ln in lines if ln.strip()]


def _downgrade_grade(grade: str) -> str:
    if grade not in GRADE_ORDER:
        return "R"
    idx = GRADE_ORDER.index(grade)
    return GRADE_ORDER[min(idx + 1, len(GRADE_ORDER) - 1)]


def _apply_vision_to_grade(grade_info: dict[str, Any], vision: VisualInspectionResult) -> tuple[dict[str, Any], str]:
    grade_key = grade_info["grade"]
    reasons: list[str] = []

    if vision.swelling_detected or vision.safety_risk == "high":
        grade_key = "R"
        reasons.append("Photo shows swelling or high safety risk — forced recycle route.")
    elif vision.condition == "damaged":
        new_grade = _downgrade_grade(grade_key)
        if new_grade != grade_key:
            reasons.append(f"Visible casing damage downgraded grade from {grade_key} to {new_grade}.")
            grade_key = new_grade
    elif vision.condition == "critical":
        grade_key = "R"
        reasons.append("Photo shows critical condition — recycle immediately.")
    elif vision.condition == "healthy":
        reasons.append("Photo inspection shows no visible safety concerns.")

    if vision.recommended_action == "recycle_immediately":
        grade_key = "R"
        reasons.append("Vision recommends immediate recycling.")

    route = match_second_life(grade_key)
    updated = {
        **grade_info,
        "grade": grade_key,
        "second_life_use": route["application"],
        "estimated_value_usd": route["value_usd"],
        "recommendation": route["recommendation"],
        "inspect_required": vision.recommended_action == "inspect_further",
    }
    routing_reason = " ".join(reasons) if reasons else "Routing based on battery health data and photo inspection."
    return updated, routing_reason


def _build_lifecycle(
    component_id: str,
    grade_info: dict[str, Any],
    prediction: dict[str, Any],
    features: dict[str, float],
    *,
    vision: VisualInspectionResult | None = None,
    routing_reason: str = "",
) -> dict[str, Any]:
    bom = _load_bom()
    passport = generate_from_bom(
        bom,
        component_id,
        soh_meta={
            "grade": grade_info["grade"],
            "soh_pct": prediction["soh_pct"],
            "cycle_count": features["cycle_count"],
            "second_life_use": grade_info["second_life_use"],
        },
    )

    disassembly = None
    if grade_info["grade"] == "R":
        disassembly = plan_disassembly(bom, component_id)

    recovered_li = sum(m.mass_kg for m in passport.materials if m.element == "Lithium")
    carbon = compute_carbon_report(
        grade=grade_info["grade"],
        capacity_ah=features["current_capacity_ah"],
        recovered_li_kg=recovered_li if grade_info["grade"] == "R" else 0,
    )

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    events = [
        *([{"event": "photo_inspected", "ts": ts, "photo_id": vision.photo_id}] if vision else []),
        {"event": "graded", "ts": ts, "grade": grade_info["grade"]},
        {"event": "passport_updated", "ts": ts},
        *(
            [{"event": "disassembly_planned", "ts": ts}]
            if disassembly
            else [{"event": "second_life_routed", "ts": ts}]
        ),
        {"event": "carbon_reported", "ts": ts},
    ]

    return {
        "component_id": component_id,
        "soh": prediction,
        "grade": grade_info,
        "passport": passport_to_dict(passport),
        "disassembly": disassembly.model_dump() if disassembly else None,
        "carbon": carbon.model_dump(),
        "vision": vision.model_dump() if vision else None,
        "routing_reason": routing_reason,
        "lifecycle_events": events,
    }


def route_component(component_id: str) -> dict[str, Any]:
    cycles = _load_cycles(component_id)
    prediction = predict_soh(cycles)
    features = prediction["features"]
    grade_info = compute_grade(prediction["soh_pct"], features)
    return _build_lifecycle(component_id, grade_info, prediction, features)


def route_component_with_vision(
    component_id: str,
    vision: VisualInspectionResult,
) -> dict[str, Any]:
    cycles = _load_cycles(component_id)
    prediction = predict_soh(cycles)
    features = prediction["features"]
    grade_info = compute_grade(prediction["soh_pct"], features)
    grade_info, routing_reason = _apply_vision_to_grade(grade_info, vision)
    return _build_lifecycle(
        component_id,
        grade_info,
        prediction,
        features,
        vision=vision,
        routing_reason=routing_reason,
    )
