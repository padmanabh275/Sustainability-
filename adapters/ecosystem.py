"""Ecosystem overview tying all four focus areas."""
from __future__ import annotations

from typing import Any

import adapters
from adapters._dashboard import dashboard_spec
from adapters.base import ComponentAdapter
from models.lifecycle import route_component


class EcosystemAdapter(ComponentAdapter):
    name = "ecosystem"
    label = "Ecosystem Overview"
    source_label = "Lifecycle Orchestrator"
    default_resource = "overview"

    def fetch(self, resource: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        component_id = (params or {}).get("component_id", "synthetic_demo")
        lifecycle = route_component(component_id)
        module_stats = []
        for comp in ["synthetic_demo", "nasa_b0005", "material_passport", "disassembly", "recyclability_design"]:
            try:
                env = adapters.get(comp)
                raw = env.fetch(env.default_resource)
                envelope = env.normalise(raw, env.default_resource)
                module_stats.append(
                    {
                        "module": env.label,
                        "id": comp,
                        "status": "active",
                        "key_metric": _key_metric(comp, envelope),
                    }
                )
            except Exception:
                module_stats.append({"module": comp, "id": comp, "status": "error", "key_metric": "—"})
        return {"lifecycle": lifecycle, "modules": module_stats}

    def normalise(self, raw: dict[str, Any], resource: str) -> dict[str, Any]:
        lc = raw["lifecycle"]
        return self.envelope(
            resource,
            entities=raw["modules"],
            events=lc.get("lifecycle_events", []),
            meta={
                "grade": lc.get("grade", {}).get("grade"),
                "soh_pct": lc.get("soh", {}).get("soh_pct"),
                "carbon_benefit": lc.get("carbon", {}).get("net_benefit_kg_co2e"),
                "route": lc.get("carbon", {}).get("route"),
            },
        )

    def default_dashboard(self, data: dict[str, Any]) -> dict[str, Any]:
        meta = data.get("meta", {})
        modules = data.get("entities", [])

        return dashboard_spec(
            "Automotive Sustainability Ecosystem",
            [
                {
                    "name": "Overview",
                    "widgets": [
                        {
                            "kind": "stat",
                            "label": "Current SOH",
                            "value": f"{meta.get('soh_pct', 0)}%",
                            "sub": f"Grade {meta.get('grade', '?')}",
                        },
                        {
                            "kind": "stat",
                            "label": "Carbon Benefit",
                            "value": f"{meta.get('carbon_benefit', 0)} kg CO2e",
                            "sub": meta.get("route", ""),
                        },
                        {
                            "kind": "table",
                            "title": "Module Status",
                            "columns": ["Module", "ID", "Status", "Key Metric"],
                            "rows": [
                                [m["module"], m["id"], m["status"], m["key_metric"]]
                                for m in modules
                            ],
                        },
                    ],
                },
                {
                    "name": "Lifecycle",
                    "widgets": [
                        {
                            "kind": "checklist",
                            "title": "Lifecycle Events",
                            "items": [{"label": f"{e.get('event')} @ {e.get('ts', '')[:19]}"} for e in data.get("events", [])],
                        },
                        {
                            "kind": "text",
                            "heading": "Four Focus Areas",
                            "body": "Battery SOH grading · Material passports · Disassembly planning · Recyclability design",
                        },
                    ],
                },
            ],
        )


def _key_metric(comp: str, envelope: dict) -> str:
    meta = envelope.get("meta", {})
    if comp in ("synthetic_demo", "nasa_b0005"):
        return f"SOH {meta.get('soh_pct', '?')}%"
    if comp == "material_passport":
        return f"Score {meta.get('recyclability_score', '?')}"
    if comp == "disassembly":
        return f"${meta.get('economic_score_usd', '?')}"
    if comp == "recyclability_design":
        return f"Best {meta.get('best_score', '?')}"
    return "—"
