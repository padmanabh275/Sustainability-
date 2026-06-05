"""AI-based material passport adapter."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from adapters._dashboard import dashboard_spec
from adapters.base import ComponentAdapter
from models.passport_generator import generate_from_bom, passport_to_dict

ROOT = Path(__file__).resolve().parent.parent
BOM_PATH = ROOT / "data" / "sample_bom" / "ev_battery_pack.json"


class MaterialPassportAdapter(ComponentAdapter):
    name = "material_passport"
    label = "Material Passport"
    source_label = "DPP Schema Generator"
    default_resource = "passport"

    def fetch(self, resource: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        bom = json.loads(BOM_PATH.read_text(encoding="utf-8"))
        soh_meta = (params or {}).get("soh_meta")
        passport = generate_from_bom(bom, "ev_battery_pack", soh_meta=soh_meta)
        return {"passport": passport_to_dict(passport), "bom": bom}

    def normalise(self, raw: dict[str, Any], resource: str) -> dict[str, Any]:
        passport = raw["passport"]
        return self.envelope(
            resource,
            entities=passport.get("materials", []),
            events=passport.get("events", []),
            meta={
                "passport_id": passport.get("passport_id"),
                "component_type": passport.get("component_type"),
                "carbon_footprint_kg": passport.get("carbon_footprint_kg"),
                "recyclability_score": passport.get("recyclability_score"),
                "soh_grade": passport.get("soh_grade"),
                "soh_pct": passport.get("soh_pct"),
                "second_life_route": passport.get("second_life_route"),
            },
        )

    def default_dashboard(self, data: dict[str, Any]) -> dict[str, Any]:
        meta = data.get("meta", {})
        entities = data.get("entities", [])
        pie_data = [{"name": e.get("element"), "value": e.get("mass_kg")} for e in entities]

        return dashboard_spec(
            "Material Passport — Digital Product Passport",
            [
                {
                    "name": "Composition",
                    "widgets": [
                        {
                            "kind": "stat",
                            "label": "Passport ID",
                            "value": (meta.get("passport_id") or "")[:8] + "...",
                            "sub": meta.get("component_type", ""),
                        },
                        {
                            "kind": "ring",
                            "label": "Recyclability Score",
                            "value": int(meta.get("recyclability_score", 0)),
                        },
                        {"kind": "pie", "title": "Material Composition (kg)", "data": pie_data},
                        {
                            "kind": "table",
                            "title": "Materials",
                            "columns": ["Element", "Mass (kg)", "Mass %", "Hazard"],
                            "rows": [
                                [e.get("element"), e.get("mass_kg"), e.get("mass_pct"), e.get("hazard")]
                                for e in entities
                            ],
                        },
                    ],
                },
                {
                    "name": "Lifecycle",
                    "widgets": [
                        {
                            "kind": "badges",
                            "items": [
                                {"label": f"SOH Grade: {meta.get('soh_grade') or 'N/A'}", "variant": "default"},
                                {"label": meta.get("second_life_route") or "unrouted", "variant": "success"},
                            ],
                        },
                        {
                            "kind": "stat",
                            "label": "Carbon Footprint",
                            "value": f"{meta.get('carbon_footprint_kg', 0)} kg CO2e",
                        },
                        {
                            "kind": "checklist",
                            "title": "Chain of Custody",
                            "items": [{"label": ev.get("event", str(ev))} for ev in data.get("events", [])],
                        },
                    ],
                },
            ],
        )
