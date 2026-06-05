"""BOM graph for disassembly planning."""
from __future__ import annotations

from typing import Any


def load_bom(path_data: dict[str, Any]) -> dict[str, Any]:
    return {
        "component_id": path_data.get("component_id", "ev_battery_pack"),
        "modules": path_data.get("modules", []),
        "materials": path_data.get("materials", []),
        "fasteners": path_data.get("fasteners", []),
        "adhesives": path_data.get("adhesives", []),
    }
