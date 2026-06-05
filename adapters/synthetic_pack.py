"""Synthetic battery pack for offline demo."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from adapters._dashboard import dashboard_spec, grade_badge_variant
from adapters._timeseries_store import generate_synthetic_cycles, read_jsonl, write_jsonl
from adapters.base import ComponentAdapter
from models.carbon import compute_carbon_report
from models.features import capacity_fade_series, degradation_factors, extract_cycle_features
from models.grading import compute_grade
from models.rul import estimate_rul_cycles
from models.soh_predictor import predict_soh

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "synthetic_demo"


class SyntheticPackAdapter(ComponentAdapter):
    name = "synthetic_demo"
    label = "Synthetic Battery Pack"
    source_label = "Synthetic Generator"
    default_resource = "soh"

    def _cycles(self) -> list[dict[str, Any]]:
        path = DATA_DIR / "cycle_history.jsonl"
        if not path.exists():
            cycles = generate_synthetic_cycles(cell_id="synthetic_demo", num_cycles=170)
            write_jsonl(path, cycles)
        return read_jsonl(path)

    def fetch(self, resource: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        cycles = self._cycles()
        return {"cycles": cycles, "resource": resource}

    def normalise(self, raw: dict[str, Any], resource: str) -> dict[str, Any]:
        cycles = raw["cycles"]
        prediction = predict_soh(cycles)
        features = prediction["features"]
        grade_info = compute_grade(prediction["soh_pct"], features)
        carbon = compute_carbon_report(
            grade=grade_info["grade"],
            capacity_ah=features["current_capacity_ah"],
        )
        rul = estimate_rul_cycles(prediction["soh_pct"], features["capacity_fade_rate"])

        return self.envelope(
            resource,
            entities=cycles[-10:],
            series=[{"name": "capacity_fade", "points": capacity_fade_series(cycles)}],
            meta={
                "soh_pct": prediction["soh_pct"],
                "soh_low": prediction["soh_low"],
                "soh_high": prediction["soh_high"],
                "cycle_count": features["cycle_count"],
                "rated_capacity_ah": features["initial_capacity_ah"],
                "remaining_capacity_ah": features["current_capacity_ah"],
                "rul_cycles": rul,
                "grade": grade_info["grade"],
                "second_life_use": grade_info["second_life_use"],
                "recommendation": grade_info["recommendation"],
                "estimated_value_usd": grade_info["estimated_value_usd"],
                "degradation_factors": degradation_factors(features),
                "carbon": carbon.model_dump(),
            },
        )

    def default_dashboard(self, data: dict[str, Any]) -> dict[str, Any]:
        meta = data.get("meta", {})
        series = data.get("series", [{}])[0].get("points", [])
        line_data = [{"cycle": p["cycle"], "capacity_ah": p["capacity_ah"]} for p in series]
        bar_data = meta.get("degradation_factors", [])
        grade = meta.get("grade", "?")

        return dashboard_spec(
            "Synthetic Battery Pack — SOH Grading",
            [
                {
                    "name": "Health",
                    "widgets": [
                        {"kind": "ring", "label": "State of Health", "value": int(meta.get("soh_pct", 0))},
                        {
                            "kind": "stat",
                            "label": "Grade",
                            "value": grade,
                            "sub": meta.get("recommendation", ""),
                        },
                        {
                            "kind": "stat",
                            "label": "Cycles",
                            "value": str(meta.get("cycle_count", 0)),
                            "sub": f"RUL ~{meta.get('rul_cycles', 0)} cycles",
                        },
                        {
                            "kind": "badges",
                            "items": [
                                {"label": f"Grade {grade}", "variant": grade_badge_variant(grade)},
                                {"label": meta.get("second_life_use", ""), "variant": "default"},
                            ],
                        },
                        {
                            "kind": "line",
                            "title": "Capacity Fade",
                            "data": line_data,
                            "x_key": "cycle",
                            "y_keys": ["capacity_ah"],
                        },
                        {
                            "kind": "bar",
                            "title": "Degradation Factors",
                            "data": [{"x": d["factor"], "y": d["impact"]} for d in bar_data],
                            "x_key": "x",
                            "y_keys": ["y"],
                        },
                    ],
                },
                {
                    "name": "Carbon",
                    "widgets": [
                        {
                            "kind": "stat",
                            "label": "Net CO2e Benefit",
                            "value": f"{meta.get('carbon', {}).get('net_benefit_kg_co2e', 0)} kg",
                            "sub": meta.get("carbon", {}).get("route", ""),
                        },
                        {
                            "kind": "text",
                            "heading": "Second-life routing",
                            "body": meta.get("recommendation", ""),
                        },
                    ],
                },
            ],
        )
