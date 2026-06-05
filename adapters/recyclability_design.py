"""Generative design for recyclability adapter."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from adapters._dashboard import dashboard_spec, grade_badge_variant
from adapters.base import ComponentAdapter
from models.recyclability_scorer import evaluate_variant, score_design, suggest_improvements

ROOT = Path(__file__).resolve().parent.parent
VARIANTS_PATH = ROOT / "data" / "design_variants" / "variants.json"


class RecyclabilityDesignAdapter(ComponentAdapter):
    name = "recyclability_design"
    label = "Recyclability Design"
    source_label = "Design Scorer + LLM Suggestions"
    default_resource = "variants"

    def fetch(self, resource: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        data = json.loads(VARIANTS_PATH.read_text(encoding="utf-8"))
        variants = []
        for v in data["variants"]:
            scored = evaluate_variant({**v, "recyclability_score": score_design(v)})
            variants.append(scored.model_dump())
        worst = min(variants, key=lambda x: x["recyclability_score"])
        suggestions = suggest_improvements(evaluate_variant(worst))
        return {"variants": variants, "suggestions": suggestions, "worst": worst}

    def normalise(self, raw: dict[str, Any], resource: str) -> dict[str, Any]:
        return self.envelope(
            resource,
            entities=raw["variants"],
            events=[{"suggestion": s} for s in raw.get("suggestions", [])],
            meta={
                "best_score": max(v["recyclability_score"] for v in raw["variants"]),
                "worst_score": raw["worst"]["recyclability_score"],
                "worst_variant": raw["worst"]["name"],
            },
        )

    def default_dashboard(self, data: dict[str, Any]) -> dict[str, Any]:
        variants = data.get("entities", [])
        suggestions = [e.get("suggestion") for e in data.get("events", [])]
        bar_data = [{"x": v["name"], "y": v["recyclability_score"]} for v in variants]
        worst = min(variants, key=lambda x: x["recyclability_score"]) if variants else {}

        return dashboard_spec(
            "Generative Design for Recyclability",
            [
                {
                    "name": "Comparison",
                    "widgets": [
                        {
                            "kind": "bar",
                            "title": "Recyclability Score by Design",
                            "data": bar_data,
                            "x_key": "x",
                            "y_keys": ["y"],
                        },
                        {
                            "kind": "table",
                            "title": "Design Variants",
                            "columns": ["Name", "Score", "Fasteners", "Adhesives", "Welds"],
                            "rows": [
                                [v["name"], v["recyclability_score"], v["fasteners"], v["adhesives"], v["welded_joints"]]
                                for v in variants
                            ],
                        },
                    ],
                },
                {
                    "name": "Suggestions",
                    "widgets": [
                        {
                            "kind": "badges",
                            "items": [
                                {
                                    "label": f"Worst: {worst.get('name', 'N/A')} ({worst.get('recyclability_score', 0)})",
                                    "variant": grade_badge_variant("C"),
                                }
                            ],
                        },
                        {
                            "kind": "checklist",
                            "title": "Improvement Suggestions",
                            "items": [{"label": s} for s in suggestions],
                        },
                    ],
                },
            ],
        )
