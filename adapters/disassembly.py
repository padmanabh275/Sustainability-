"""Intelligent disassembly and material recovery adapter."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from adapters._dashboard import dashboard_spec
from adapters.base import ComponentAdapter
from models.disassembly_planner import plan_disassembly

ROOT = Path(__file__).resolve().parent.parent
BOM_PATH = ROOT / "data" / "sample_bom" / "ev_battery_pack.json"


class DisassemblyAdapter(ComponentAdapter):
    name = "disassembly"
    label = "Disassembly Planner"
    source_label = "BOM Graph Optimizer"
    default_resource = "plan"

    def fetch(self, resource: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        bom = json.loads(BOM_PATH.read_text(encoding="utf-8"))
        component_id = (params or {}).get("component_id", "ev_battery_pack")
        plan = plan_disassembly(bom, component_id)
        return {"plan": plan.model_dump(), "bom": bom}

    def normalise(self, raw: dict[str, Any], resource: str) -> dict[str, Any]:
        plan = raw["plan"]
        return self.envelope(
            resource,
            entities=[y for y in plan.get("yields", [])],
            events=[{"step": s["step"], "action": s["action"], "tool": s["tool"]} for s in plan.get("steps", [])],
            meta={
                "component_id": plan.get("component_id"),
                "total_steps": plan.get("total_steps"),
                "economic_score_usd": plan.get("economic_score_usd"),
            },
        )

    def default_dashboard(self, data: dict[str, Any]) -> dict[str, Any]:
        meta = data.get("meta", {})
        yields = data.get("entities", [])
        steps = data.get("events", [])

        return dashboard_spec(
            "Disassembly & Material Recovery",
            [
                {
                    "name": "Teardown",
                    "widgets": [
                        {
                            "kind": "stat",
                            "label": "Total Steps",
                            "value": str(meta.get("total_steps", 0)),
                            "sub": f"Est. recovery value ${meta.get('economic_score_usd', 0)}",
                        },
                        {
                            "kind": "checklist",
                            "title": "Disassembly Sequence",
                            "items": [{"label": f"Step {s['step']}: {s['action']} ({s['tool']})"} for s in steps],
                        },
                    ],
                },
                {
                    "name": "Recovery",
                    "widgets": [
                        {
                            "kind": "bar",
                            "title": "Recovery Value by Material ($)",
                            "data": [{"x": y["material"], "y": y["value_usd"]} for y in yields],
                            "x_key": "x",
                            "y_keys": ["y"],
                        },
                        {
                            "kind": "table",
                            "title": "Recovery Yields",
                            "columns": ["Material", "Mass (kg)", "Recovery %", "Value ($)"],
                            "rows": [
                                [y["material"], y["mass_kg"], y["recovery_pct"], y["value_usd"]]
                                for y in yields
                            ],
                        },
                    ],
                },
            ],
        )
