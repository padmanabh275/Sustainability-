"""NASA PCoE battery cell adapter (B0005 proxy data)."""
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
DATA_DIR = ROOT / "data" / "nasa_b0005"


class NasaBatteryAdapter(ComponentAdapter):
    name = "nasa_b0005"
    label = "NASA B0005 Cell"
    source_label = "NASA PCoE (proxy)"
    default_resource = "soh"

    def _cycles(self) -> list[dict[str, Any]]:
        path = DATA_DIR / "cycle_history.jsonl"
        if not path.exists():
            # NASA B0005-like fade profile until .mat ingest runs
            cycles = generate_synthetic_cycles(
                cell_id="B0005",
                initial_capacity=1.85,
                num_cycles=168,
                fade_per_cycle=0.0055,
                seed=5,
            )
            write_jsonl(path, cycles)
        return read_jsonl(path)

    def fetch(self, resource: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        return {"cycles": self._cycles(), "resource": resource, "cell": "B0005"}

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
                "cell": "B0005",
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
                "degradation_factors": degradation_factors(features),
                "carbon": carbon.model_dump(),
            },
        )

    def default_dashboard(self, data: dict[str, Any]) -> dict[str, Any]:
        meta = data.get("meta", {})
        series = data.get("series", [{}])[0].get("points", [])
        line_data = [{"cycle": p["cycle"], "soh_pct": p["soh_pct"]} for p in series]
        grade = meta.get("grade", "?")

        return dashboard_spec(
            "NASA B0005 — Second-Life Grading",
            [
                {
                    "name": "SOH",
                    "widgets": [
                        {"kind": "ring", "label": "SOH", "value": int(meta.get("soh_pct", 0))},
                        {
                            "kind": "stat",
                            "label": "Uncertainty",
                            "value": f"{meta.get('soh_low')}-{meta.get('soh_high')}%",
                            "sub": "prediction interval",
                        },
                        {
                            "kind": "badges",
                            "items": [
                                {"label": f"Grade {grade}", "variant": grade_badge_variant(grade)},
                                {"label": "NASA PCoE", "variant": "default"},
                            ],
                        },
                        {
                            "kind": "line",
                            "title": "SOH vs Cycle",
                            "data": line_data,
                            "x_key": "cycle",
                            "y_keys": ["soh_pct"],
                        },
                        {
                            "kind": "table",
                            "title": "Recent Cycles",
                            "columns": ["Cycle", "Capacity (Ah)", "SOH %", "Temp C"],
                            "rows": [
                                [
                                    e.get("cycle"),
                                    e.get("capacity_ah"),
                                    e.get("soh_pct"),
                                    e.get("temp_c"),
                                ]
                                for e in data.get("entities", [])
                            ],
                        },
                    ],
                },
                {
                    "name": "Routing",
                    "widgets": [
                        {
                            "kind": "text",
                            "heading": "Second-life recommendation",
                            "body": meta.get("recommendation", ""),
                            "level": "h2",
                        },
                        {
                            "kind": "progress_list",
                            "title": "Health Indicators",
                            "items": [
                                {"label": "Thermal stress", "value": min(100, int(meta.get("degradation_factors", [{}])[1].get("impact", 0)))},
                                {"label": "Cycle stress", "value": min(100, int(meta.get("degradation_factors", [{}])[0].get("impact", 0)))},
                            ],
                        },
                    ],
                },
            ],
        )
