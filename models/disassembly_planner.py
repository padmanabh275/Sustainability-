"""Teardown sequence optimizer."""
from __future__ import annotations

from typing import Any

from schemas import DisassemblyPlan, DisassemblyStep, RecoveryYield

RECOVERY_RATES = {
    "Lithium": 0.95,
    "Cobalt": 0.90,
    "Nickel": 0.88,
    "Aluminum": 0.98,
    "Copper": 0.97,
    "Plastics": 0.45,
}

MATERIAL_PRICES = {
    "Lithium": 12.0,
    "Cobalt": 28.0,
    "Nickel": 18.0,
    "Aluminum": 2.5,
    "Copper": 8.0,
    "Plastics": 0.5,
}


def plan_disassembly(bom: dict[str, Any], component_id: str) -> DisassemblyPlan:
    steps: list[DisassemblyStep] = []
    step_num = 1

    for adhesive in bom.get("adhesives", []):
        steps.append(
            DisassemblyStep(
                step=step_num,
                action=f"Heat and separate {adhesive}",
                tool="heat gun",
                ppe="heat-resistant gloves",
                hazard_level="medium",
                estimated_minutes=15,
            )
        )
        step_num += 1

    for fastener in bom.get("fasteners", []):
        steps.append(
            DisassemblyStep(
                step=step_num,
                action=f"Remove {fastener}",
                tool="torque wrench",
                estimated_minutes=8,
            )
        )
        step_num += 1

    for module in bom.get("modules", []):
        steps.append(
            DisassemblyStep(
                step=step_num,
                action=f"Extract module: {module}",
                tool="lifting fixture",
                hazard_level="medium",
                estimated_minutes=20,
            )
        )
        step_num += 1

    steps.append(
        DisassemblyStep(
            step=step_num,
            action="Sort recovered materials by chemistry",
            tool="sorting bins",
            estimated_minutes=10,
        )
    )

    yields: list[RecoveryYield] = []
    total_value = 0.0
    for mat in bom.get("materials", []):
        element = mat.get("element", "Unknown")
        mass = float(mat.get("mass_kg", 0))
        rate = RECOVERY_RATES.get(element, 0.7)
        price = MATERIAL_PRICES.get(element, 1.0)
        value = mass * rate * price
        total_value += value
        yields.append(
            RecoveryYield(
                material=element,
                mass_kg=mass,
                recovery_pct=rate * 100,
                value_usd=round(value, 2),
            )
        )

    return DisassemblyPlan(
        component_id=component_id,
        steps=steps,
        yields=yields,
        total_steps=len(steps),
        economic_score_usd=round(total_value, 2),
    )
