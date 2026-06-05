"""Material passport generation."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from schemas import MaterialEntry, MaterialPassport, ProvenanceRecord


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_from_bom(bom: dict[str, Any], component_id: str, soh_meta: dict | None = None) -> MaterialPassport:
    materials = [
        MaterialEntry(
            element=m.get("element", "Unknown"),
            mass_kg=float(m.get("mass_kg", 0)),
            mass_pct=float(m.get("mass_pct", 0)),
            hazard=m.get("element") in {"Lithium", "Cobalt"},
        )
        for m in bom.get("materials", [])
    ]
    total_mass = sum(m.mass_kg for m in materials)
    carbon = total_mass * 12.5

    passport = MaterialPassport(
        component_type=bom.get("component_type", "ev_battery_pack"),
        component_id=component_id,
        materials=materials,
        provenance=[
            ProvenanceRecord(stage="manufactured", location="OEM Plant A", timestamp=_now()),
        ],
        carbon_footprint_kg=round(carbon, 2),
        recyclability_score=float(bom.get("recyclability_score", 55)),
        events=[{"event": "passport_created", "ts": _now()}],
    )

    if soh_meta:
        passport.soh_grade = soh_meta.get("grade")
        passport.soh_pct = soh_meta.get("soh_pct")
        passport.cycle_count = soh_meta.get("cycle_count")
        passport.second_life_route = soh_meta.get("second_life_use")
        passport.events.append({"event": "soh_graded", "ts": _now(), "grade": soh_meta.get("grade")})

    return passport


def passport_to_dict(passport: MaterialPassport) -> dict[str, Any]:
    return json.loads(passport.model_dump_json())
