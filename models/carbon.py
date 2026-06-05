"""Carbon impact calculations."""
from __future__ import annotations

from schemas import CarbonReport


MANUFACTURING_KG_PER_KWH = 75.0
SECOND_LIFE_DEFERRAL_FACTOR = 0.65
RECYCLING_CREDIT_PER_KG_LI = 8.5


def compute_carbon_report(
    *,
    grade: str,
    capacity_ah: float,
    voltage: float = 3.7,
    recovered_li_kg: float = 0.0,
) -> CarbonReport:
    energy_kwh = (capacity_ah * voltage) / 1000
    manufacturing = energy_kwh * MANUFACTURING_KG_PER_KWH

    if grade == "R":
        recycling = recovered_li_kg * RECYCLING_CREDIT_PER_KG_LI
        return CarbonReport(
            manufacturing_kg_co2e=round(manufacturing, 2),
            recycling_recovery_kg_co2e=round(recycling, 2),
            net_benefit_kg_co2e=round(recycling, 2),
            route="recycle",
        )

    savings = manufacturing * SECOND_LIFE_DEFERRAL_FACTOR
    return CarbonReport(
        manufacturing_kg_co2e=round(manufacturing, 2),
        second_life_savings_kg_co2e=round(savings, 2),
        net_benefit_kg_co2e=round(savings, 2),
        route="second_life",
    )
