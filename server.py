"""MCP server for automotive sustainability platform."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from fastmcp import FastMCP, FastMCPApp
from prefab_ui.app import PrefabApp

import tools
from ui.prefab_apps import build_battery_photo_app

battery_photo = FastMCPApp("BatteryPhotoCheck")


@battery_photo.ui()
def battery_upload_app() -> PrefabApp:
    """Upload a battery photo in the browser for AI visual inspection and sustainability routing."""
    return build_battery_photo_app()


@battery_photo.tool()
def process_battery_photo(
    files: list, component_id: str = "synthetic_demo"
) -> dict:
    """Analyse an uploaded battery photo; returns vision + lifecycle JSON for the UI."""
    return tools.process_uploaded_photo(files, component_id)


@battery_photo.tool()
def process_sample_photo(
    photo_id: str, component_id: str = "synthetic_demo"
) -> dict:
    """Analyse a sample battery photo; returns vision + lifecycle JSON for the UI."""
    return tools.process_sample_for_app(photo_id, component_id)


mcp = FastMCP(
    "mcp-sustainability",
    instructions=(
        "AI-driven automotive sustainability tools: fetch_component_data for SOH/battery data, "
        "sustainability_crud for local JSON storage, route_component for end-to-end lifecycle "
        "routing (SOH → passport → disassembly → carbon), generate_passport, plan_disassembly, "
        "evaluate_design, suggest_design_improvements. Use list_components to see available modules. "
        "View dashboards via ui/prompt_to_app.py REPL (e.g. 'show nasa_b0005'). "
        "For in-browser photo upload, run: fastmcp dev apps server.py"
    ),
)

mcp.add_provider(battery_photo)


@mcp.tool()
def fetch_component_data(
    component: str, resource: str | None = None, params: dict[str, Any] | None = None
) -> dict:
    """Fetch data for a component adapter (nasa_b0005, synthetic_demo, material_passport, disassembly, recyclability_design, ecosystem)."""
    return tools.fetch_component_data(component=component, resource=resource, params=params)


@mcp.tool()
def sustainability_crud(
    op: str, component: str, key: str | None = None, payload: Any = None
) -> dict:
    """CRUD on data/<component>/ files. op: read, write, append, delete, list."""
    return tools.sustainability_crud(op=op, component=component, key=key, payload=payload)


@mcp.tool()
def list_components() -> list[dict]:
    """List all registered component adapters."""
    return tools.list_components()


@mcp.tool()
def route_component(component_id: str) -> dict:
    """End-to-end lifecycle: SOH grade → passport update → disassembly (if Grade R) → carbon report."""
    return tools.route_component_tool(component_id)


@mcp.tool()
def generate_passport(component_id: str = "ev_battery_pack", soh_meta: dict | None = None) -> dict:
    """Generate a DPP-aligned material passport from BOM data, optionally enriched with SOH metadata."""
    return tools.generate_passport(component_id=component_id, soh_meta=soh_meta)


@mcp.tool()
def plan_disassembly(component_id: str = "ev_battery_pack") -> dict:
    """Generate an optimized disassembly plan with recovery yields from the sample EV battery BOM."""
    return tools.plan_disassembly_tool(component_id=component_id)


@mcp.tool()
def evaluate_design(variant_id: str) -> dict:
    """Score a design variant for recyclability (design_a, design_b, design_c)."""
    return tools.evaluate_design(variant_id)


@mcp.tool()
def suggest_design_improvements(variant_id: str) -> dict:
    """Get generative design suggestions to improve recyclability of a variant."""
    return tools.suggest_design_improvements(variant_id)


@mcp.tool()
def get_dashboard_spec(component: str, params: dict[str, Any] | None = None) -> dict:
    """Return the Prefab dashboard spec for a component (use with ui/prompt_to_app.py)."""
    return tools.get_dashboard_spec(component=component, params=params)


@mcp.tool()
def list_sample_photos() -> list[dict]:
    """List the 4 sample battery photos available for visual inspection (ids 1–4)."""
    return tools.list_sample_photos()


@mcp.tool()
def inspect_battery_photo(photo_id: str) -> dict:
    """Analyse a sample battery photo with OpenAI Vision. photo_id is 1, 2, 3, or 4."""
    return tools.inspect_battery_photo(photo_id)


@mcp.tool()
def route_with_photo(photo_id: str) -> dict:
    """Inspect photo then run full lifecycle routing with vision merged into grade decision."""
    return tools.route_with_photo(photo_id)


if __name__ == "__main__":
    mcp.run()
