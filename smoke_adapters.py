"""Smoke test all component adapters."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import adapters
import tools


def main() -> None:
    full = "--full" in sys.argv
    comps = [a["id"] for a in adapters.list_adapters()] if full else [
        "synthetic_demo", "nasa_b0005", "material_passport", "disassembly", "recyclability_design"
    ]
    ok = 0
    for comp in comps:
        try:
            env = tools.fetch_component_data(comp)
            spec = tools.get_dashboard_spec(comp)
            tabs = len(spec.get("params", {}).get("tabs", []))
            soh = env.get("meta", {}).get("soh_pct", "—")
            print(f"  OK  {comp:25} tabs={tabs}  soh={soh}")
            ok += 1
        except Exception as e:
            print(f"  FAIL {comp:25} {e}")
    lifecycle = tools.route_component_tool("synthetic_demo")
    print(f"  OK  lifecycle orchestrator  grade={lifecycle['grade']['grade']}")
    print(f"\n{ok}/{len(comps)} adapters passed.")


if __name__ == "__main__":
    main()
